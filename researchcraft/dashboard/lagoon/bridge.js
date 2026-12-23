// 석호 지도를 기본 대시보드에 끼운다. 상세·카드·판단 저장은 app.js의 함수를 그대로 쓴다.
(() => {
  const old = $('campus-map'), host = document.createElement('div');
  host.id = 'lagoon'; old.before(host); old.style.display = 'none'; $('map-theme').style.display = 'none';
  const json = async options => { const r = await fetch('/api/lagoon', {cache: 'no-store', ...options}); if (!r.ok) throw Error(await r.text()); return r.json(); };
  // 지도의 숫자는 전체 기간 기준이므로 목록도 전체 기간으로 연다.
  const show = (id, next) => { period = {mode: 'all', from: '', to: '', label: '전체 기간'}; showDepartment(id, next); };
  const map = Lagoon.mount(host, {base: '/static/lagoon', get root() { return state.root; }, open: openDepartment,
    reviews: (id, mode) => show(id, mode === 'handled' ? 'handled' : 'needs_review'), complete: id => show(id, 'complete'),
    alarm: n => `<svg viewBox="-132 -76 74 62" aria-hidden="true">${reviewFire(n)}</svg>`,
    load: () => json(), save: layout => json({method: 'POST', headers: {'Content-Type': 'application/json', 'X-Campus-Token': state.token}, body: JSON.stringify(layout)}),
    cards: async () => state.cards.filter(c => c.state === 'handled' && !c.answer).map(c => ({department: c.department, name: identityText(c) || c.tool,
      problem: c.review ? [c.review.issue, ...(c.review.reasons || [])] : [], decision: [WORDS[c.decision?.decision], c.decision?.note].filter(Boolean).join(' · '), key: c.key})),
    cardsCommand: d => `python researchcraft/campus.py cards --department ${d} --status handled`,
    buildSteps: ['researchcraft/docs/guide_new_department.md를 읽고 역할과 목적을 먼저 나에게 물어봐 줘.', '내 확인을 받은 뒤 campus.py new-department로 만들고 관계를 campus.json에 등록해 줘.']});
  function data() {
    const snap = snapshotAt();
    return {departments: state.campus.departments.map(d => {
      const s = deptCounts(d.folder), i = snap?.departments?.[d.folder];
      const status = s.review ? '검토 필요 ' + s.review : s.handled ? '처리 대기 ' + s.handled : s.complete ? '생성 완료 ' + s.complete : '카드 없음';
      return {id: d.folder, name: d.label, kind: d.kind, status, review: s.review, handled: s.handled, complete: s.complete,
        facts: [['하는 일', d.role], ['카드', `검토 필요 ${s.review} · 처리 대기 ${s.handled} · 생성 완료 ${s.complete}`], ['파일', i ? `${fmt(i.files)}개 · ${size(i.bytes)}` : '관측 없음']]};
    }), edges: confirmedRelations(state.campus.relations).filter(r => r.from !== r.to).map(r => ({from: r.from, to: r.to, label: r.label || '', reference: r.kind === 'reference'}))};
  }
  const original = renderCampus;
  window.renderCampus = () => { original(); document.querySelectorAll('.map-problems').forEach(n => n.remove()); map.update(data()); };
  window.lagoonMap = map;
  if (state) renderCampus();
})();
