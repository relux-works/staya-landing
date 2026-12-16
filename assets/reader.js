import {computeSelectionFocusChain} from './focus.js';

const tree = document.getElementById('tree');
const query = document.getElementById('query');
const role = document.getElementById('role');
const detail = document.getElementById('detail');
const result = document.getElementById('result');
const links = [...tree.querySelectorAll('[data-node]')];

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function link(text, href, className) {
  const node = element('a', text, className);
  node.href = href;
  return node;
}

async function load() {
  const response = await fetch('./index.json');
  const {preview} = await response.json();
  const base = new URL('.', new URL(preview.manifest, response.url));
  const [graphResponse, rulesResponse] = await Promise.all([
    fetch(new URL('spec-graph.json', base)), fetch(new URL('rules.ndjson', base)),
  ]);
  if (!graphResponse.ok || !rulesResponse.ok) throw new Error('Preview unavailable');
  const graph = await graphResponse.json();
  const rules = (await rulesResponse.text()).trim().split('\n').map(line => JSON.parse(line));
  const chapters = new Map(graph.chapters.map(c => [c.id, c]));
  const edges = graph.chapters.flatMap(c => c.requires.map(source => ({
    source, target: c.id, kind: 'supports', id: source + '/' + c.id,
  })));
  let current = null;

  function selectChapter(id) {
    current = id;
    query.value = '';
    update();
    if (matchMedia('(max-width: 760px)').matches) detail.scrollIntoView();
  }

  function trace(title, related) {
    const p = element('p', title + ' ', 'trace');
    for (const key of related) {
      const target = link(chapters.get(key).title, key + '/');
      p.append(target);
    }
    return p;
  }

  function update() {
    const allowed = new Set(role.value ? graph.classes[role.value] : chapters.keys());
    for (const id of allowed) {
      for (const source of chapters.get(id).requires) allowed.add(source);
    }
    if (!allowed.has(current)) current = null;
    const term = query.value.trim().toLowerCase();
    const selected = term ? null : current;
    const chain = computeSelectionFocusChain(edges, selected, true);
    const matches = rules.filter(r => allowed.has(r.chapter) &&
      (!selected || r.chapter === selected) &&
      (r.id + ' ' + r.text + ' ' + chapters.get(r.chapter).title).toLowerCase().includes(term));
    for (const a of links) {
      const id = a.dataset.node;
      a.hidden = !allowed.has(id) || Boolean(term && !matches.some(r => r.chapter === id));
      a.classList.toggle('selected', selected === id);
      a.classList.toggle('dependency', chain.upNodes.has(id));
      a.classList.toggle('descendant', chain.downNodes.has(id));
      if (selected === id) a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    }
    result.textContent = matches.length + (matches.length === 1 ? ' requirement' : ' requirements') +
      (selected ? ' in this chapter' : ' across the selected scope');
    detail.replaceChildren();
    if (selected) {
      detail.append(element('h2', chapters.get(selected).title));
      if (chain.upNodes.size) detail.append(trace('Requires', chain.upNodes));
      if (chain.downNodes.size) detail.append(trace('Used by', chain.downNodes));
      detail.append(link('Read the chapter →', selected + '/'));
    } else {
      detail.append(element('h2', term ? 'Search results' : 'All requirements'));
    }
    if (!matches.length) detail.append(element('p', 'Try a different phrase or reset the class filter.'));
    for (const r of matches) {
      const p = element('p', '', 'rule');
      p.append(link(r.id, r.chapter + '/#' + r.id, 'id'), document.createTextNode(r.text));
      detail.append(p);
    }
  }
  for (const a of links) {
    a.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      selectChapter(a.dataset.node);
    });
  }
  query.addEventListener('input', () => { current = null; update(); });
  role.addEventListener('change', () => { current = null; update(); });
  document.getElementById('clear').addEventListener('click', () => {
    query.value = ''; role.value = ''; current = null; update();
  });
  document.querySelector('.filters').hidden = false;
  update();
}

load().catch(() => {
  result.textContent = 'The interactive index is unavailable. Open a chapter below to read its text.';
});
