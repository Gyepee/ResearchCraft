// 모든 카드 목록이 공유하는 카드 배치와 선택 막대. 부처별 내용은 슬롯(spec 함수)으로 받는다.
// 배치 순서·선택 동작의 원본 규격: researchcraft/docs/contract_dashboard_cards.md
const cardState = value => value === 'complete' ? 'complete' : value === 'handled' ? 'handled' : 'needs_review';
const cardStatus = value => ({complete: '생성 완료', handled: '처리 대기'}[cardState(value)] || '검토 필요');

const {add: addCardElement, addCodeText, setCodeText, layoutCard, selectionBar} = (() => {
  function add(parent, tag, value) {
    const element = document.createElement(tag);
    element.textContent = value;
    parent.append(element);
    return element;
  }
  // 백틱 안 글자와 파일 이름은 인라인 코드로 보인다. 문장은 글자 그대로 넣는다(HTML 해석 없음).
  function setCodeText(element, value) {
    const text = String(value ?? '');
    const codeTokens = /`([^`\r\n]+)`|\b[\w.-]+(?:\/[\w.-]+)*\.(?:py|sh|r|m|jl|js|json|yaml|yml|toml|csv|tsv|md|txt|svg|png)\b/g;
    element.replaceChildren();
    let start = 0;
    for (const match of text.matchAll(codeTokens)) {
      element.append(text.slice(start, match.index));
      add(element, 'code', match[1] ?? match[0]);
      start = match.index + match[0].length;
    }
    element.append(text.slice(start));
  }
  function addCodeText(parent, tag, value) {
    const element = add(parent, tag, '');
    setCodeText(element, value);
    return element;
  }
  function makeCard(parent, title, identity, status) {
    const card = add(parent, 'article', '');
    card.className = 'card state-' + status;
    const head = add(card, 'div', '');
    head.className = 'cardhead';
    add(head, 'h3', title);
    add(head, 'span', cardStatus(status)).className = 'badge ' + status;
    if (identity) addCodeText(card, 'div', identity).className = 'identity';
    return card;
  }
  // 1 머리 · 2 기본 정보 줄 · 3 그림 한 장 · 4 요약 · 5 이 카드 선택 · 6 링크 버튼 · 7 출처 펼침 · 8 내 판단 남기기
  function layoutCard(grid, spec) {
    const status = cardState(spec.status);
    const card = makeCard(grid, spec.title || spec.id, spec.meta, status);
    card.classList.add('review-card');
    if (spec.figure) thumbnail(card, spec.figure, spec.figureLabel || spec.id, spec.figureAlt);
    else if (spec.missing) add(card, 'p', spec.missing).className = 'muted review-missing';
    const info = add(card, 'div', '');
    info.className = 'review-caption';
    spec.info?.(info);
    if (!info.hasChildNodes()) info.remove();
    spec.select?.(card);
    const links = (spec.links || []).filter(Boolean);
    if (links.length || spec.actions) {
      const chips = add(card, 'div', '');
      chips.className = 'chips';
      for (const item of links) {
        const chip = addCodeText(chips, 'button', item.label);
        chip.type = 'button';
        chip.className = 'chip';
        chip.title = item.title || item.label;
        chip.dataset.view = item.href;
        chip.dataset.title = item.title || item.label;
      }
      spec.actions?.(chips);
    }
    if (spec.source) {
      const source = add(card, 'details', '');
      add(source, 'summary', '출처');
      spec.source(source);
    }
    if (spec.decision) {
      const controls = add(card, 'details', '');
      add(controls, 'summary', '내 판단 남기기');
      spec.decision(controls);
    }
    return card;
  }
  function thumbnail(card, artifact, label, alt = label) {
    if (!artifact?.href) return;
    const button = add(card, 'button', '');
    button.type = 'button';
    button.className = 'thumb';
    button.dataset.view = artifact.href;
    button.dataset.title = label;
    const image = add(button, 'img', '');
    image.className = 'artifact';
    image.loading = 'lazy';
    image.src = artifact.href;
    image.alt = alt;
    image.onerror = () => {
      button.replaceChildren();
      add(button, 'span', '그림을 불러오지 못했습니다 · 원본 다시 열기');
    };
  }

  function sameKindMatches(items, selected, kindOf, isSelected) {
    const kinds = new Set(selected.map(kindOf));
    if (kinds.size !== 1 || kinds.has('')) return [];
    return items.filter(item => kinds.has(kindOf(item)) && !isSelected(item));
  }
  function selectionBar(parent, onChange) {
    const toolbar = add(parent, 'div', '');
    toolbar.className = 'toolbar';
    const count = add(toolbar, 'strong', '선택 0건');
    const all = add(toolbar, 'button', '현재 목록 전체 선택');
    const same = add(toolbar, 'button', '같은 카드 종류 전체 선택');
    const clear = add(toolbar, 'button', '선택 해제');
    for (const button of [all, same, clear]) button.type = 'button';
    const selected = new Set();

    function control(card, id, canSave = true) {
      const label = add(card, 'label', '');
      label.className = 'session-select';
      const box = add(label, 'input', '');
      box.type = 'checkbox';
      box.value = id;
      box.dataset.cardSelection = '';
      label.append(' 이 카드 선택');
      box.onchange = () => {
        if (box.checked) selected.add(id);
        else selected.delete(id);
        onChange();
      };
      card.classList.add('review-selectable');
      card.onclick = event => {
        if (!window.getSelection()?.toString() &&
            !event.target.closest('button,a,input,label,select,textarea,summary,form,details')) box.click();
      };
      if (!canSave) add(card, 'p', '현재 근거 확인 대기 · 선택 및 복사 가능').className = 'muted card-review-unavailable';
    }

    // items는 「더 보기」 뒤까지 포함한 현재 탭·부처의 전체 목록이다.
    function sync(grid, items, keyOf, kindOf, labelOf = () => undefined) {
      const isSelected = item => selected.has(keyOf(item));
      const active = items.filter(isSelected);
      const matching = sameKindMatches(items, active, kindOf, isSelected);
      const labels = new Set(active.map(labelOf));
      const label = labels.size === 1 ? labels.values().next().value : null;
      count.textContent = '선택 ' + active.length + '건';
      all.disabled = items.length === active.length;
      same.textContent = label ? label + ' 전체 선택' : '같은 카드 종류 전체 선택';
      same.disabled = !matching.length;
      clear.disabled = !active.length;
      function select(list) {
        for (const item of list) selected.add(keyOf(item));
        onChange();
      }
      all.onclick = () => select(items);
      same.onclick = () => select(matching);
      clear.onclick = () => {
        for (const item of active) selected.delete(keyOf(item));
        onChange();
      };
      grid.querySelectorAll('input[data-card-selection]').forEach(box => {
        box.checked = selected.has(box.value);
        box.closest('article').classList.toggle('review-selected', box.checked);
      });
      return active;
    }

    return {toolbar, selected, control, sync};
  }
  return {add, addCodeText, setCodeText, layoutCard, selectionBar};
})();
