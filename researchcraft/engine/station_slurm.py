"""Slurm 한도·대기열·실측을 읽기만 한다. 전산시설 화면을 열거나 가리킬 때만 조회하고 25초 동안 다시 쓴다."""
import os
import re
import pwd
import time
import subprocess
import threading
from datetime import datetime

lock = threading.Lock()
cache = {}
ERRORS = (OSError, ValueError, IndexError, KeyError, subprocess.SubprocessError)

def query(*args):
    return subprocess.run(list(args), check=True, timeout=5,
                          capture_output=True, text=True).stdout.strip()

def gib(text, default='M'):
    m = re.fullmatch(r'([0-9.]+)([KMGT]?)', text)
    if not m:
        raise ValueError(text)
    return float(m[1]) * 1024**('KMGT'.index(m[2] or default)-2)

def seconds(text):
    days, _, rest = text.rpartition('-')
    value = int(days or 0)*86400
    return value+sum(int(x)*60**i for i,x in enumerate(reversed(rest.split(':'))))

def tres(text):
    return dict(p.split('=',1) for p in text.split(',') if '=' in p)

def limits(conf):
    user = pwd.getpwuid(os.getuid()).pw_name
    q = query('sacctmgr','-nP','show','qos',conf['qos'],'format=name,MaxJobsPU,MaxSubmitPU,MaxTRESPU').split('|')
    if q[0]!=conf['qos']:
        raise ValueError()
    v=tres(q[3])
    jobs=[int(q[1])] if q[1] else []
    submits=[int(q[2])] if q[2] else []
    assoc=query('sacctmgr','-nP','show','assoc','user='+user,'format=Account,Partition,MaxJobs,MaxSubmit').splitlines()
    if not assoc:raise ValueError()
    for line in assoc:
        _,part,j,s=line.split('|')
        if part in ('',conf['partition']):
            if j:jobs.append(int(j))
            if s:submits.append(int(s))
    return dict(cpu=int(v['cpu']),ram=gib(v['mem']),jobs=min(jobs,default=None),
                submits=min(submits,default=None))

def queue():
    fmt='JobID:16|,ArrayJobID:16|,ArrayTaskID:18|,State:24|,QOS:32|,Partition:32|,TimeUsed:24|,tres-alloc:200'
    rows=[]
    for line in query('squeue','--me','-hr','-O',fmt).splitlines():
        job,array,index,state,qos,part,elapsed,raw=map(str.strip,line.split('|'))
        v=tres(raw)
        rows.append(dict(job=job,array=array,index=index,state=state,qos=qos,partition=part,
                         elapsed=seconds(elapsed),cpu=int(v['cpu']) if 'cpu' in v else None,
                         ram=gib(v['mem']) if 'mem' in v else None))
    return rows

def metrics(running):
    targets={r['job']+'.batch':r for r in running if r['job'].isdecimal()}
    if not targets or len(targets)>64:return
    stats=query('sstat','-j',','.join(targets),'-nP','--format=JobID,AveCPU,AveRSS,MaxRSS,NTasks')
    for line in stats.splitlines():
        try:
            k,cpu,rss,peak,n=line.split('|')
            r=targets[k]
            if r['elapsed']>0 and int(n)>0:
                r.update(cpu_seconds=seconds(cpu)*int(n),cores=seconds(cpu)*int(n)/r['elapsed'],rss=gib(rss,'K')*int(n),peak=gib(peak,'K'))
        except ERRORS:
            continue

def collect(conf):
    d=dict(at=datetime.now().astimezone().isoformat(),limits=None,idle=None,rows=None,job=conf)
    try:
        rows=queue()
    except ERRORS:
        return d
    d['rows']=rows
    try:d['limits']=limits(conf)
    except ERRORS:pass
    try:
        nodes=query('sinfo','-p',conf['partition'],'-N','-h','-o','%c %m %T').splitlines()
        if nodes:
            d['idle']=sum(state=='idle' and int(cpu.rstrip('+'))>=conf['job_cpu'] and int(mem.rstrip('+'))>=conf['job_ram_gib']*1024
                          for cpu,mem,state in (line.split() for line in nodes))
    except ERRORS:pass
    try:metrics([r for r in rows if r['state']=='RUNNING' and r['qos']==conf['qos']])
    except ERRORS:pass
    return d

def sample(conf):
    with lock:
        if not cache or cache['conf']!=conf or time.monotonic()-cache['when']>=25:
            data=collect(conf)
            prev={r['job']:r for r in cache.get('data',{}).get('rows') or []}
            for row in data['rows'] or []:
                old=prev.get(row['job'])
                if old and 'cpu_seconds' in old and 'cpu_seconds' in row:
                    elapsed=row['elapsed']-old['elapsed']
                    used=row['cpu_seconds']-old['cpu_seconds']
                    if elapsed>0 and used>=0:
                        row.update(recent=used/elapsed,interval=elapsed)
            cache.update(data=data,conf=conf,when=time.monotonic())
        return cache['data']
