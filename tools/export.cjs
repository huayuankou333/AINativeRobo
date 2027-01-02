// Run with `node tools/export.cjs`. The site itself needs no build step.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { domains, products, trials } = require('../catalog.js');
process.chdir(path.join(__dirname, '..'));
const read = (file) => fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
const write = (file, text) => fs.writeFileSync(file, text, 'utf8');
const mime = { '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2' };
function inline(file) {
  return `data:${mime[path.extname(file)]};base64,` + fs.readFileSync(file).toString('base64');
}
const photos = Object.fromEntries(
  fs
    .readdirSync('assets')
    .filter((f) => f.endsWith('.webp'))
    .sort()
    .map((f) => ['assets/' + f, inline('assets/' + f)]),
);
const html = read('index.html')
  .replace('<link rel="stylesheet" href="style.css" />', () => `<style>\n${read('style.css')}\n</style>`)
  .replace(/assets\/[\w.-]+\.(?:svg|woff2|png)/g, inline)
  .replace(
    /<script src="(\w+).js"><\/script>/g,
    (_, name) =>
      `<script>\n${name === 'app' ? 'window.galleryImages=' + JSON.stringify(photos) + ';\n' : ''}${read(name + '.js')}\n</script>`,
  )
  .replace(
    '</body>',
    () =>
      `<template id="licenses"><pre>${['manrope', 'space']
        .map((f) => read(`assets/${f}.LICENSE.txt`))
        .join('\n')
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')}</pre></template>\n</body>`,
  );
assert(!html.includes('<script src=') && !html.includes('href="style.css"'));
write('gallery/NL2Product-Cases.html', html);
const order = Object.keys(domains);
const pad = (n) => String(n).padStart(2, '0');
const link = (k) => `[${domains[k][0]}](${k}.md)`;
const ids = new Set(products.map((p) => p.id));
assert.equal(ids.size, products.length);
for (const p of products) {
  assert(order.includes(p.type));
  assert(photos[`assets/${p.id}.webp`] && photos[`assets/${p.id}-detail.webp`]);
}
for (const key of Object.keys(trials)) assert(ids.has(key));
function entry(p) {
  const r = trials[p.id];
  const views = [`${p.id}.webp`, `${p.id}-detail.webp`];
  if (p.id === 'echo') views.push('echo-exploded.webp');
  if (p.id === 'roam') views.push('layers.webp');
  const caption =
    p.id === 'arc'
      ? '左：外观概念。右：复评使用的仿真测试架。'
      : p.id === 'roam'
        ? '外观、特写和分解图均为概念示意，不是本次盲测提交的 CAD。'
        : '产品设计示意';
  const images = views
    .map(
      (file, i) =>
        `<img width="${views.length === 3 ? 28 : 38}%" alt="${p.name[0]} · ${i + 1}" src="../assets/${file}">`,
    )
    .join(' ');
  const record = r
    ? `\n\n### ${r.code} · ${r.label[0]}\n\n| 初步得分 | 工况通过 | 整机验收 |\n| --- | --- | --- |\n| ${r.score}/100 | ${r.passed}/${r.total}（${+((100 * r.passed) / r.total).toFixed(1)}%） | ${r.pending ? '待定' : '未通过'} |\n\n${r.note[0]}`
    : '\n\n> 概念设计，尚无整机仿真或实物验收结果。';
  return `## ${p.id.toUpperCase()} · ${p.name[0]}\n\n<p align="center">${images}</p>\n\n*${caption}*\n\n**产品需求**　${p.brief[0]}\n\n**整机设计**　${p.design[0]}\n\n**${r ? '验证方法' : '计划如何验收'}**　${p.check[0]}${record}\n\n<details>\n<summary>English · ${p.name[1]}</summary>\n\n**Brief**　${p.brief[1]}\n\n**Design**　${p.design[1]}\n\n**${r ? 'Verification' : 'Proposed checks'}**　${p.check[1]}\n\n${r ? r.note[1] : 'Concept only. No whole-product simulation or physical acceptance result is available.'}\n\n</details>`;
}
const cards = order.map((key, i) => {
  const siblings = products.filter((p) => p.type === key);
  assert(siblings.length && fs.existsSync(`gallery/covers/${key}.png`));
  const title = `${pad(i + 1)} · ${domains[key][0]}`;
  const nav = `[← 案例库](../README.md)　 /　 ${link(order[(i + order.length - 1) % order.length])} ← 上一领域　 /　 下一领域 → ${link(order[(i + 1) % order.length])}`;
  write(
    `gallery/${key}.md`,
    `# ${title} · ${domains[key][1]}\n\n${nav}\n\n${siblings.map(entry).join('\n\n---\n\n')}\n\n---\n\n${nav}\n`,
  );
  return `    <td width="25%"><a href="gallery/${key}.md"><img width="100%" src="gallery/covers/${key}.png" alt="${title}"></a></td>`;
});
let grid = '<table>\n';
for (let i = 0; i < cards.length; i += 4) grid += '  <tr>\n' + cards.slice(i, i + 4).join('\n') + '\n  </tr>\n';
grid += '</table>';
const readme = read('README.md');
assert(readme.includes('<!-- gallery -->'));
write(
  'README.md',
  readme.replace(
    /<!-- gallery -->[\s\S]*?<!-- end gallery -->/,
    `<!-- gallery -->\n${grid}\n<!-- end gallery -->`,
  ),
);
console.log(
  `${order.length} domains · ${products.length} cases · ${Object.keys(photos).length} images · offline HTML + GitHub gallery`,
);
