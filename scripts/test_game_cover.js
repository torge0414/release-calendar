// Regression checks for priority covers and the DLC header's actual JPEG ratio.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const context = {
  document: {createElement: () => ({classList: {add() {}}, querySelector: () => ({textContent: ''})})},
  esc: s => String(s), phColor: () => '#000', firstChar: () => 'D'
};
vm.createContext(context);
vm.runInContext(html.slice(html.indexOf('const DAY_MS'), html.indexOf('/* 平台官方矢量')) +
  '\ntoday = readBeijingDay(new Date("2026-10-01T04:00:00Z"));', context);
vm.runInContext(html.slice(html.indexOf('const PICONS'), html.indexOf('function phColor')), context);   // card() 依赖内联平台图标表
vm.runInContext(html.slice(html.indexOf('function esc('), html.indexOf('\n', html.indexOf('function esc('))), context);
vm.runInContext(html.slice(html.indexOf('function card('), html.indexOf('function firstChar(')), context);
vm.runInContext(html.slice(html.indexOf('function cf('), html.indexOf('/* ---------- 电影')), context);
const cover = 'img/example_priority_cover.jpg';
const fixture = {title: "Example Priority Cover", cover_img: cover, year: 2026, month: 10, day: 9,
  plats: [{key: 'steam', name: 'Steam', img: 'https://example.test/ultrawide-package.jpg'}]};
assert(context.card(fixture).innerHTML.includes('class="cover" data-src="' + cover + '"'), 'Covers load on demand from data-src, priority cover first');
const cardHtml = context.card(fixture).innerHTML;
const candAttr = cardHtml.match(/data-cand="([^"]*)"/);
assert(candAttr, 'Cover image carries data-cand attribute');
const decodeAttr = s => s.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
assert.deepEqual(JSON.parse(decodeAttr(candAttr[1])), [cover, 'https://example.test/ultrawide-package.jpg'], 'data-cand HTML attribute decodes back to the full JSON candidate list');
const mkImg = (cand, current) => {
  const ph = {style: {}};
  return {src: current, dataset: {cand: JSON.stringify(cand)}, style: {}, parentNode: {querySelector: () => ph}, ph, getAttribute: k => current};
};
const twoImg = mkImg([cover, 'https://example.test/ultrawide-package.jpg'], cover);
context.cf(twoImg);
assert.equal(twoImg.src, 'https://example.test/ultrawide-package.jpg', 'cf advances to next candidate on load error');
const lastImg = mkImg([cover], cover);
context.cf(lastImg);
assert.equal(lastImg.style.display, 'none', 'cf hides broken image when no candidate remains');
assert.equal(lastImg.ph.style.display, 'flex', 'cf shows placeholder when no candidate remains');
const names = new Set();
const image = {naturalWidth: 460, naturalHeight: 215, classList: {add: x => names.add(x)}};
context.ckw(image);
assert(!names.has('wide'), 'Normal DLC header must not use the letterboxed wide-banner mode');
context.ckw({...image, naturalWidth: 707, naturalHeight: 232});
assert(names.has('wide'), 'Existing wide-banner behavior must remain intact');
function jpegDimensions(bytes) {
  assert.equal(bytes.readUInt16BE(0), 0xffd8);
  for (let offset = 2; offset < bytes.length;) {
    assert.equal(bytes[offset++], 0xff);
    while (bytes[offset] === 0xff) offset++;
    const marker = bytes[offset++];
    if (marker === 0xd9 || marker === 0xda) break;
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) continue;
    const length = bytes.readUInt16BE(offset);
    assert(length >= 2 && offset + length <= bytes.length);
    if ([0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf].includes(marker)) {
      return {height: bytes.readUInt16BE(offset + 3), width: bytes.readUInt16BE(offset + 5)};
    }
    offset += length;
  }
  return null;
}
const data = JSON.parse(fs.readFileSync(path.join(root, 'releases.json'), 'utf8'));
const localCovers = data.groups
  .flatMap(g => g.games)
  .map(g => g.cover_img)
  .filter(src => typeof src === 'string' && src.startsWith('img/'));
assert(localCovers.length > 0, 'Expected at least one local game cover in releases.json');
for (const localCover of localCovers) {
  const dimensions = jpegDimensions(fs.readFileSync(path.join(root, localCover)));
  assert(dimensions && dimensions.width >= 400, localCover + ': width must be >= 400');
  assert(
    dimensions.width / dimensions.height >= 1.7 && dimensions.width / dimensions.height <= 2.35,
    localCover + ': aspect ratio outside 1.7–2.35'
  );
}
assert.equal(context.gameTitle('星球大战：银河赛车手™'), '星球大战：银河赛车手');
assert.equal(context.gameTitle('Star Wars® Galactic Racer™'), 'Star Wars Galactic Racer');
assert.equal(context.gameTitle('超级枪弹辩驳２×２'), '超级枪弹辩驳2×2');
const noPrice = context.card({title: '测试', year: 2026, month: 10, day: 9,
  plats: [{key: 'ps', name: 'PS', url: 'https://example.test/'}]}).innerHTML;
assert(noPrice.includes('暂无价格'), 'A platform without price must say so instead of showing a bare icon');
const roundedPrices = context.card({...fixture, plats: [
  {key: 'steam', name: 'Steam', price: 208.6},
  {key: 'ps', name: 'PlayStation', price: 232.2},
  {key: 'ns', name: 'Nintendo Switch', price: 0}
]}).innerHTML;
assert(roundedPrices.includes('aria-label="Steam ¥209"') && roundedPrices.includes('¥209</a>'));
assert(roundedPrices.includes('aria-label="PlayStation HK$232"') && roundedPrices.includes('HK$232</a>'));
assert(roundedPrices.includes('aria-label="Nintendo Switch HK$0"') && roundedPrices.includes('HK$0</a>'));
console.log('Game cover valid: priority source, suitable JPEG ratio, data-cand JSON attribute and fallback, unchanged wide-banner fallback, title symbols, rounded prices and missing prices');
