// The pictures shown when a page is shared (1200 x 630, JPEG): the site, Le
// Petit Herbier, and one per author who has a sheet there, in both languages.
// Drawn with the paintings of public/herbier; written to public/social/.
//
//   npx playwright install chromium      once
//   node scripts/social-cards.mjs        after a change in data/herbier.yaml
//
// Run by hand and committed: the site itself never needs a browser to build.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { loadCorpus, loadHerbier } from '../src/lib/corpus.mjs';
import { pigment } from '../src/lib/tree.mjs';
import { typo } from '../src/lib/text.mjs';

const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url)('playwright');
const ROOT = process.cwd();
const data = (f, type) => `data:${type};base64,${fs.readFileSync(path.join(ROOT, f)).toString('base64')}`;
const art = (n) => data(`public/herbier/${n}.webp`, 'image/webp');
const font = (pkg, f) => data(`node_modules/@fontsource-variable/${pkg}/files/${f}.woff2`, 'font/woff2');
const logo = fs.readFileSync(path.join(ROOT, 'public/brand/ecosophia-logo.svg'), 'utf8');
const css = `
@font-face{font-family:F;src:url(${font('fraunces', 'fraunces-latin-opsz-normal')});font-weight:100 900}
@font-face{font-family:S;src:url(${font('instrument-sans', 'instrument-sans-latin-wght-normal')});font-weight:400 700}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#f3eee3;color:#2a2219;font:500 26px/1.35 S;position:relative;overflow:hidden}
h1{font:600 68px/1.06 F;letter-spacing:-.02em;text-wrap:balance}
.t{position:absolute;left:72px;top:64px;width:610px;height:400px;display:flex;flex-direction:column;justify-content:center;gap:22px}
.logo{position:absolute;left:66px;bottom:30px;width:210px}.logo svg{width:210px;height:auto;display:block}
.s{position:absolute;display:grid;place-items:center}.s i{position:absolute;inset:0;opacity:.26;-webkit-mask:var(--w) center/contain no-repeat;mask:var(--w) center/contain no-repeat}
.s img{position:relative;max-width:80%;max-height:84%;filter:drop-shadow(1px 4px 4px rgb(42 34 25/.22))}
.who{display:flex;align-items:center;gap:20px}.who .s{width:112px;height:112px;margin:-8px 0}.who b{font:600 34px/1.1 F}.who span{color:#6a5e4f}`;
const spec = (img, tint, wash, style) => `<div class="s" style="${style};--w:url(${art(`wash-${wash}`)})"><i style="background:${tint}"></i><img src="${art(img)}"></div>`;
const page = (body) => `<!doctype html><meta charset="utf-8"><style>${css}</style>${body}<div class="logo">${logo}</div>`;

const c = loadCorpus();
const cards = [];
for (const lang of ['en', 'fr']) {
  const T = (en, fr) => typo(lang === 'fr' ? fr : en, lang);
  cards.push([
    `${lang}/ecosophia`,
    page(`<div class="t"><h1>${T('Who read whom, and what they disagreed on', 'Qui a lu qui, et sur quoi portent les désaccords')}</h1><p>${T(`${c.authors.length} authors of political ecology`, `${c.authors.length} auteurs de l'écologie politique`)}</p></div>
    ${['arne-naess', 'rachel-carson', 'andre-gorz', 'francoise-deaubonne'].map((a, i) => spec(`portrait-${a}`, pigment(c.authorById[a].token), 'round', `width:262px;height:262px;left:${692 + (i % 2) * 228}px;top:${58 + Math.floor(i / 2) * 256}px`)).join('')}`),
  ]);
  cards.push([
    `${lang}/herbier`,
    page(`<div class="t"><h1 style="font-size:84px">Le Petit Herbier</h1><p style="font-size:32px">${T('One author, one book, two minutes', 'Un auteur, un livre, deux minutes')}</p></div>${spec('page-herbier', pigment('branch-technocritique'), 'round', 'width:480px;height:480px;left:668px;top:70px')}`),
  ]);
  for (const s of loadHerbier()) {
    const question = typo(s.question[lang], lang);
    const size = question.length > 58 ? 52 : question.length > 40 ? 60 : 68;
    cards.push([
      `${lang}/${s.author}`,
      page(`<div class="t"><h1 style="font-size:${size}px">${question}</h1><div class="who">${spec(`portrait-${s.author}`, pigment(s.a.token), 'round', 'position:relative')}<p><b>${s.a.name}</b><br><span>Le Petit Herbier</span></p></div></div>${spec(s.object, pigment(s.a.token), 'round', 'width:480px;height:480px;left:682px;top:70px')}`),
    ]);
  }
}

const browser = await chromium.launch();
await Promise.all(
  cards.map(async ([name, html]) => {
    const p = await browser.newPage({ viewport: { width: 1200, height: 630 } });
    await p.setContent(html, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    const out = path.join(ROOT, 'public/social', `${name}.jpg`);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.screenshot({ path: out, type: 'jpeg', quality: 84 });
    await p.close();
  }),
);
await browser.close();
console.log(`social: ${cards.length} cards written to public/social/`);
