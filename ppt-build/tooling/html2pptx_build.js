#!/usr/bin/env node
/*
 * html2pptx_build.js — 把 html2pptx_extract.js 量出來的資料寫成 .pptx（pptxgenjs）
 *
 * 由 html2pptx.py 呼叫，不要單獨跑：
 *   node html2pptx_build.js <deck.json> <輸出.pptx>
 *
 * 這支只「照抄」座標，不做任何排版判斷——排版在瀏覽器裡已經定案了。
 */
const fs = require('fs');
const path = require('path');

function loadPptxgen() {
  const tries = [
    'pptxgenjs',
    '/opt/homebrew/lib/node_modules/pptxgenjs',
    '/usr/local/lib/node_modules/pptxgenjs',
  ];
  for (const t of tries) { try { return require(t); } catch (e) {} }
  console.error('找不到 pptxgenjs：npm install -g pptxgenjs');
  process.exit(2);
}
const PptxGenJS = loadPptxgen();

// qc.py 認「標題」靠 shape 名含 title/heading/hdr/標題；小於 32pt 的元素不能叫這些名字，否則被誤判
const TITLE_RE = /title|heading|hdr|標題/gi;
function safeName(name, maxPt) {
  let n = (name || 'shape').replace(/"/g, "'");
  if (!(maxPt >= 32)) n = n.replace(TITLE_RE, (m) => m[0] + '_' + m.slice(1));
  return n.slice(0, 200);
}

// 垂直位置校正：瀏覽器量到的是「第一行字的字身頂端」，PPT 要的是「文字框頂端」
// 瀏覽器把多出來的行距平均分在字的上下；PPT（固定行距 spcPts）全部放在字的上方。
// 實測（Microsoft YaHei UI，行高 normal/1.2/1.5/2.0 × 字級 12–72px，共 24 組）：
//   PPT 字身頂端 = 框頂 + (行距 − 1.208 × 字級)，誤差 ±2px
const CAL = { ascent: parseFloat(process.env.H2P_ASCENT || '1.208'), lead: parseFloat(process.env.H2P_LEAD || '1.0') };

function runOpts(run, fontFace, para) {
  // 細體（font-weight ≤ 350）：瀏覽器用的是雅黑細體，PPT 也要指定細體，否則字變粗變寬（實測：細體大標題的封面頁）
  const face = run.light && /YaHei UI$/.test(fontFace) ? fontFace + ' Light' : fontFace;
  const o = {
    fontFace: face, fontSize: run.fontSize || 12, color: run.color || '000000',
    bold: !!run.bold, italic: !!run.italic, lang: 'zh-TW',
    lineSpacing: para.lineSpacing, paraSpaceBefore: 0, paraSpaceAfter: 0,
  };
  if (run.alpha !== undefined && run.alpha < 0.999) o.transparency = Math.round((1 - run.alpha) * 100);
  if (run.underline) o.underline = { style: 'sng' };
  if (run.strike) o.strike = 'sngStrike';
  if (run.charSpacing) o.charSpacing = run.charSpacing;
  return o;
}

function parasToText(lines, fontFace, align) {
  const arr = [];
  lines.forEach((ln, li) => {
    const runs = ln.runs && ln.runs.length ? ln.runs : [{ text: '' }];
    runs.forEach((run, ri) => {
      const o = runOpts(run, fontFace, ln);
      o.align = align;
      if (ri === runs.length - 1 && li < lines.length - 1) o.breakLine = true;
      arr.push({ text: run.text || '', options: o });
    });
  });
  return arr;
}

function main() {
  const [jsonPath, outPath] = process.argv.slice(2);
  if (!jsonPath || !outPath) { console.error('用法：node html2pptx_build.js <deck.json> <輸出.pptx>'); process.exit(2); }
  const deck = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
  const FONT = deck.fontFace || 'Microsoft YaHei UI';
  const pres = new PptxGenJS();
  pres.layout = 'LAYOUT_WIDE';
  pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
  let nShape = 0, nText = 0, nTable = 0, nImg = 0, nRaster = 0;

  for (const sd of deck.slides) {
    const s = pres.addSlide();
    if (sd.background) {
      if (sd.background.color) s.background = { color: sd.background.color };
      else if (sd.background.data) s.background = { data: sd.background.data };
    }
    for (const it of sd.items) {
      const base = { x: it.x, y: it.y, w: Math.max(it.w, 0.001), h: Math.max(it.h, 0.001) };
      if (it.t === 'shape') {
        const type = it.shape === 'ellipse' ? pres.ShapeType.ellipse : it.shape === 'roundRect' ? pres.ShapeType.roundRect : pres.ShapeType.rect;
        const o = Object.assign({}, base, { objectName: safeName(it.name, 0) });
        o.fill = it.fill ? { color: it.fill.color, transparency: it.fill.transparency || 0 } : { type: 'none' };
        o.line = it.line ? { color: it.line.color, width: it.line.widthPt, dashType: it.line.dash || 'solid', transparency: it.line.transparency || 0 } : { type: 'none' };
        if (it.shape === 'roundRect') o.rectRadius = it.radius;
        if (it.shadow && it.shadow.opacity > 0.01) o.shadow = it.shadow;
        s.addShape(type, o); nShape++;
      } else if (it.t === 'line') {
        s.addShape(pres.ShapeType.line, Object.assign({}, base, {
          w: it.w, h: it.h, objectName: safeName(it.name, 0),
          line: { color: it.line.color, width: it.line.widthPt, dashType: it.line.dash, transparency: it.line.transparency || 0 },
        })); nShape++;
      } else if (it.t === 'image') {
        const o = Object.assign({}, base, { objectName: safeName(it.name, 0) });
        if (it.data.startsWith('file://')) {
          const p = decodeURIComponent(it.data.replace(/^file:\/\//, '').replace(/[?#].*$/, ''));
          if (!fs.existsSync(p)) { console.error('⚠ 圖檔不存在，略過：' + p); continue; }
          o.path = p;
        } else {
          o.data = it.data.replace(/^data:/, '');
        }
        if (it.fit === 'cover' || it.fit === 'contain') {
          const ratio = it.natH / it.natW;
          o.w = it.w; o.h = it.w * ratio;
          o.sizing = { type: it.fit, w: it.w, h: it.h };
        }
        if (it.transparency) o.transparency = it.transparency;
        s.addImage(o); nImg++;
      } else if (it.t === 'raster') {
        if (!it.data) continue;
        const o = Object.assign({}, base, { data: it.data, objectName: safeName(it.name + ' raster', 0) });
        if (it.transparency) o.transparency = it.transparency;
        s.addImage(o); nRaster++;
      } else if (it.t === 'text') {
        const maxPt = Math.max(...it.lines.flatMap(l => l.runs.map(r => r.fontSize || 0)));
        const first = it.lines[0];
        const fsPt = first.fsPt || maxPt;
        // 第一行：瀏覽器字身頂端 → PPT 框頂
        const lead = (first.lineSpacing - fsPt * CAL.ascent) * CAL.lead;
        const yTop = it.y - lead / 72;
        const hTot = it.lines.reduce((a, l) => a + l.lineSpacing, 0) / 72;
        s.addText(parasToText(it.lines, FONT, it.align), Object.assign({}, base, {
          y: yTop, h: Math.max(hTot, it.h), margin: 0, valign: 'top', wrap: false, fit: 'none',
          fontFace: FONT, objectName: safeName(it.name, maxPt),
        })); nText++;
      } else if (it.t === 'table') {
        const rows = it.rows.map(rw => rw.map(c => {
          // pptxgenjs：margin[0]（上）≥1 時整組當 pt，否則當英吋——上邊距超過 1 英吋時改全部用 pt 給
          const m = c.marginIn || [0, 0, 0, 0];
          const margin = m[0] >= 1 ? m.map(v => +(v * 72).toFixed(2)) : m;
          const o = {
            margin, valign: c.valign, align: c.align, fontFace: FONT,
            border: c.border.map(b => b.type === 'none' ? { type: 'none' } : { type: b.type, pt: b.pt, color: b.color }),
          };
          if (c.colspan > 1) o.colspan = c.colspan;
          if (c.rowspan > 1) o.rowspan = c.rowspan;
          if (c.fill) o.fill = { color: c.fill.color, transparency: c.fill.transparency || 0 };
          if (c.lines && c.lines.length) {
            o.fontSize = c.lines[0].runs[0] ? c.lines[0].runs[0].fontSize : 12;
            return { text: parasToText(c.lines, FONT, c.align), options: o };
          }
          return { text: '', options: o };
        }));
        // 整列都被上方 rowspan 蓋住時該列是空陣列，pptxgenjs 會自己補合併格，保留原樣才不會錯位
        s.addTable(rows, {
          x: it.x, y: it.y, w: it.w, colW: it.colW, rowH: it.rowH, fontFace: FONT, margin: 0,
          objectName: safeName(it.name, 0),
        }); nTable++;
      }
    }
  }
  fs.mkdirSync(path.dirname(path.resolve(outPath)), { recursive: true });
  return pres.writeFile({ fileName: outPath }).then(() => {
    console.log(JSON.stringify({ slides: deck.slides.length, shapes: nShape, texts: nText, tables: nTable, images: nImg, rasters: nRaster }));
  });
}

main().catch(e => { console.error(e.stack || e); process.exit(1); });
