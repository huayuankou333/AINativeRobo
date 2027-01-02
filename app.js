// Hash navigation keeps every case linkable on GitHub Pages and in an offline copy.
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const photoSrc = (path) => window.galleryImages?.[path] ?? path;
const main = $('#main');
const keys = Object.keys(domains);
const byDomain = (key) => products.filter((item) => item.type === key);
const number = (n) => String(n).padStart(2, '0');
const icon = (id) => `<svg aria-hidden="true" class="i-${id}"><use href="#${id}"/></svg>`;
const caseUrl = (item) => `#domain/${item.type}/${item.id}`;
const concept = ['概念设计', 'Concept'];
const labels = $$('[data-en]').map((el) => [el, [el.textContent, el.dataset.en]]);
let lang = new URL(location.href).searchParams.get('lang') === 'en' ? 'en' : 'zh';
const t = (pair) => pair[lang === 'en' ? 1 : 0];
const text = (zh, en) => t([zh, en]);
let photoIndex = 0;
const title = () => text('产品案例库', 'Case Gallery');
const domainLabel = (key) => t(domains[key]);
const code = (item) => item.id.toUpperCase();
const itemLabel = (item) => `${code(item)} · ${t(item.name)}`;
const typeLabel = (item) => t(trials[item.id]?.label ?? concept);
const roundArrow = `<span class="circle">${icon('ne')}</span>`;

function card(item, index, all) {
  const count = byDomain(item.type).length;
  const coverName = item.type === 'personal' ? 'Personal & outdoor' : domains[item.type][1];
  const label = all ? code(item) : text(domains[item.type][0], coverName);
  const detail = all ? t(item.name) : text(coverName, byDomain(item.type).map(code).join(' · '));
  const countText = text(`${count} 个案例`, `${count} ${count === 1 ? 'case' : 'cases'}`);
  return `<a class="card ${item.id}" href="${caseUrl(item)}" aria-label="${all ? itemLabel(item) : `${label} · ${countText}`}">
    <div class="index">${number(index + 1)}<i></i></div>
    <span class="meta ${all && trials[item.id] ? 'recorded' : ''}">${all ? typeLabel(item) : countText}</span>
    <div class="art"><img src="${photoSrc(`assets/${item.id}.webp`)}" alt="" draggable="false"></div>
    <div class="caption"><div><h2>${label}</h2><p lang="${all ? lang : 'en'}">${detail}</p></div>${roundArrow}</div>
  </a>`;
}

function gallery(all) {
  document.title = title() + ' · NL2Product';
  const selection = all ? products : keys.map((k) => byDomain(k)[0]);
  return `<section aria-labelledby="title" class="gallery ${all ? 'all' : ''}">
    <div class="intro">
      <canvas id="wave" aria-hidden="true"></canvas>
      <div class="headline"><p class="eyebrow">${text('CASE GALLERY', 'NJU-LINK / NL2PRODUCT')}</p><h1 id="title">${title()}<i></i></h1></div>
      <div class="tools">
        <div class="switch">
          <a href="#domains" ${!all ? 'aria-current="page"' : ''}>${icon('grid')}${text('按领域', 'Domains')} <b>${number(keys.length)}</b></a>
          <a href="#cases" ${all ? 'aria-current="page"' : ''}>${icon('stack')}${text('全部案例', 'All cases')} <b>${number(products.length)}</b></a>
        </div>
        <button id="openSearch" class="circle" aria-label="${text('搜索案例', 'Search cases')}" aria-haspopup="dialog">${icon('search')}</button>
      </div>
    </div>
    <div class="grid">${selection.map((item, i) => card(item, i, all)).join('')}</div>
    <p class="notice">${text('产品图为设计示意。详情页单独列出已有的仿真结果，仿真不代替实物测试。', 'Images illustrate design intent. Where available, simulation results are listed separately and do not imply physical testing.')}</p>
  </section>`;
}

function views(item) {
  const list = [[`assets/${item.id}.webp`, text('整机外观', 'Overview')]];
  const detail =
    item.id === 'arc'
      ? text('测试架', 'Test rig')
      : item.id === 'echo'
        ? text('内部布局', 'Interior')
        : text('细节特写', 'Close-up');
  list.push([`assets/${item.id}-detail.webp`, detail]);
  if (item.id === 'roam' || item.id === 'echo')
    list.push([
      item.id === 'roam' ? 'assets/layers.webp' : 'assets/echo-exploded.webp',
      text('分解示意', 'Exploded'),
    ]);
  return list;
}

function outcome(r) {
  const rate = +((100 * r.passed) / r.total).toFixed(1);
  return `<section class="outcome" aria-labelledby="report">
    <h2 id="report">${text('仿真记录', 'Simulation record')} <span>${r.code}</span></h2>
    <dl>
      <div><dt>${text('初步得分', 'Preliminary score')}</dt><dd>${r.score}<small> / 100</small></dd></div>
      <div><dt>${text('有效工况通过率', 'Scenarios passed')}</dt><dd>${r.passed}/${r.total}<small> · ${rate}%</small></dd></div>
      <div><dt>${text('整机验收', 'Product verdict')}</dt><dd>${r.pending ? text('待定', 'Pending') : text('未通过', 'Failed')}</dd></div>
    </dl>
    <p>${t(r.note)}</p>
  </section>`;
}

function casePage(item) {
  document.title = `${itemLabel(item)} · ${title()} · NL2Product`;
  const siblings = byDomain(item.type);
  const idx = keys.indexOf(item.type);
  const prev = keys[(idx + keys.length - 1) % keys.length];
  const next = keys[(idx + 1) % keys.length];
  const trial = trials[item.id];
  const photos = views(item);
  const tabs = siblings
    .map(
      (p) =>
        `<a ${p === item ? 'aria-current="page"' : ''} href="${caseUrl(p)}"><img alt="" src="${photoSrc(`assets/${p.id}.webp`)}"><span><strong>${code(p)}</strong>${t(p.name)}</span></a>`,
    )
    .join('');
  const steps = [
    [text('产品需求', 'Product brief'), item.brief],
    [text('整机设计', 'Product design'), item.design],
    [trial ? text('验证方法', 'Verification') : text('计划如何验收', 'Proposed checks'), item.check],
  ];
  return `<article class="case ${item.id}">
    <div class="crumbs">
      <a href="#domains" class="back">${icon('arrow')}${text('案例库', 'Gallery')}</a><span>/</span><h1>${domainLabel(item.type)}</h1>
      <div class="pager">
        <span>${number(idx + 1)} / ${number(keys.length)}</span>
        <a class="circle prev" aria-label="${text('上一领域', 'Previous domain')}: ${domainLabel(prev)}" href="#domain/${prev}">${icon('arrow')}</a>
        <a class="circle" aria-label="${text('下一领域', 'Next domain')}: ${domainLabel(next)}" href="#domain/${next}">${icon('arrow')}</a>
      </div>
    </div>
    ${siblings.length > 1 ? `<div class="siblings">${tabs}</div>` : ''}
    <div class="spread">
      <div class="stage">
        <div class="photo-tools"><span>${item.id === 'roam' ? text('概念图 · 非盲测提交', 'Concept · not the submission') : text('设计示意', 'Design illustration')}</span><button class="circle" id="expand" aria-haspopup="dialog" aria-label="${text('放大图片', 'Enlarge image')}">${icon('maximize')}</button></div>
        <div class="photo"><img id="product" src="${photoSrc(photos[photoIndex][0])}" alt="${itemLabel(item)} · ${photos[photoIndex][1]}"></div>
        <div class="switch" aria-label="${text('切换视图', 'Select view')}" role="group">${photos.map((p, i) => `<button data-photo="${i}" aria-pressed="${i === photoIndex}">${p[1]}</button>`).join('')}</div>
      </div>
      <section class="info">
        <p class="eyebrow">${typeLabel(item)}</p>
        <h2>${code(item)}<i></i></h2><p class="name">${t(item.name)}</p>
        ${steps.map(([label, description], i) => `<section class="step"><h3><span>${number(i + 1)}</span>${label}</h3><p>${t(description)}</p></section>`).join('')}
      </section>
    </div>
    ${trial ? outcome(trial) : `<p class="notice">${text('此案例为概念设计，尚无整机仿真或实物验收结果。', 'Concept only. No whole-product simulation or physical acceptance result is available.')}</p>`}
    <div class="turn"><a href="#cases" class="back">${icon('grid')}${text('全部案例', 'All cases')}</a><a href="#domain/${next}"><span>${text('下一领域', 'Next domain')}</span>${domainLabel(next)}${icon('arrow')}</a></div>
  </article>`;
}

const finder = $('#finder');
const zoom = $('#zoom');
const query = $('#query');
function search() {
  const input = query.value.trim().toLowerCase();
  const matches = products.filter((p) =>
    [p.id, ...p.name, ...domains[p.type], typeLabel(p), trials[p.id]?.code]
      .join(' ')
      .toLowerCase()
      .includes(input),
  );
  $('#results').innerHTML =
    matches
      .map(
        (p) =>
          `<a href="${caseUrl(p)}"><img alt="" src="${photoSrc(`assets/${p.id}.webp`)}"><span><strong>${itemLabel(p)}</strong><small>${domainLabel(p.type)} · ${typeLabel(p)}</small></span>${icon('ne')}</a>`,
      )
      .join('') || `<p>${text('没有匹配的案例，请换一个关键词。', 'No matches. Try another keyword.')}</p>`;
  $('#results').scrollTop = 0;
}
function showFinder() {
  query.value = '';
  search();
  finder.showModal();
}
query.addEventListener('input', search);
query.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') $('#results a')?.click();
});
$('#results').addEventListener('click', (e) => {
  if (e.target.closest('a')) finder.close();
});
for (const dialog of [zoom, finder]) {
  dialog.querySelector('[data-close]').onclick = () => dialog.close();
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog) dialog.close();
  });
}
function bindViews(item) {
  const photos = views(item);
  const image = $('#product');
  for (const button of $$('[data-photo]'))
    button.onclick = () => {
      photoIndex = Number(button.dataset.photo);
      for (const el of $$('[data-photo]')) el.setAttribute('aria-pressed', el === button);
      image.src = photoSrc(photos[photoIndex][0]);
      image.alt = `${itemLabel(item)} · ${photos[photoIndex][1]}`;
    };
  $('#expand').onclick = image.onclick = () => {
    $('#zoom img').src = image.src;
    $('#zoom img').alt = image.alt;
    zoom.showModal();
  };
}
function setMenu(open) {
  $('.menu').setAttribute('aria-expanded', open);
  $('.menu use').setAttribute('href', open ? '#close' : '#menu');
  $('#nav').classList.toggle('open', open);
}
$('.menu').onclick = () => setMenu(!$('#nav').classList.contains('open'));
document.addEventListener('click', (e) => {
  if (!e.target.closest('.menu')) setMenu(false);
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') setMenu(false);
  if (e.key === '/' && !e.ctrlKey && !e.metaKey && !$('dialog[open]')) {
    e.preventDefault();
    showFinder();
  }
});
$('#top').onclick = () => {
  window.scrollTo(0, 0);
  $('.brand').focus({ preventScroll: true });
};
function localize() {
  document.documentElement.lang = text('zh-CN', 'en');
  labels.forEach(([el, pair]) => (el.textContent = t(pair)));
  for (const a of $$('[data-project]'))
    a.href = `https://nju-link.github.io/AINativeRobo/?lang=${lang}#${a.dataset.project}`;
  for (const button of $$('[data-lang]')) button.setAttribute('aria-pressed', button.dataset.lang === lang);
  $('.menu').setAttribute('aria-label', text('导航菜单', 'Navigation'));
  for (const close of $$('[data-close]')) close.setAttribute('aria-label', text('关闭', 'Close'));
  zoom.setAttribute('aria-label', text('放大图片', 'Enlarged view'));
  query.placeholder = text('搜索领域、产品名或案例编号', 'Search domain, product or case ID');
}
function render() {
  const [page, key, id] = location.hash.slice(1).split('/');
  const group = byDomain(key);
  const item = page === 'domain' && (group.find((p) => p.id === id) || group[0]);
  if (item) {
    main.innerHTML = casePage(item);
    bindViews(item);
  } else {
    main.innerHTML = gallery(page === 'cases');
    $('#openSearch').onclick = showFinder;
    drawWave($('#wave'));
  }
}
for (const button of $$('[data-lang]'))
  button.onclick = () => {
    if (lang === button.dataset.lang) return;
    lang = button.dataset.lang;
    const url = new URL(location.href);
    url.searchParams.set('lang', lang);
    history.replaceState(null, '', url);
    localize();
    render();
  };
window.addEventListener('hashchange', () => {
  for (const dialog of $$('dialog[open]')) dialog.close();
  const currentLang = new URL(location.href).searchParams.get('lang') === 'en' ? 'en' : 'zh';
  if (lang !== currentLang) {
    lang = currentLang;
    localize();
  }
  photoIndex = 0;
  render();
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
});
localize();
render();
