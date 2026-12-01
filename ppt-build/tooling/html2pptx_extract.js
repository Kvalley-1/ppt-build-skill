/*
 * html2pptx_extract.js — 在 Chrome 裡跑，把已審過的 HTML 投影片「量」成結構化資料
 *
 * 由 html2pptx.py 注入頁面執行（page.evaluate），不要單獨跑。
 *
 * 原理：
 *   瀏覽器已經把每個框、每一行字排好了——位置、寬高、在哪個字換行，全部讀得到。
 *   以前 agent 手寫轉換程式，靠「幾個字一行 × 行高 × 1.22」猜高度，猜錯就爆框、一輪輪修。
 *   這裡改成直接讀瀏覽器算好的結果，照抄進 pptxgenjs：
 *     · 文字：逐字量座標 → 依瀏覽器的換行位置硬斷行（PPT 不會自己重新折行）
 *     · 色塊／框線／圓角：原生 shape（可編輯）
 *     · 表格：原生 table（可編輯）
 *     · 漸層、SVG、旋轉、濾鏡這類 PPT 做不出來的裝飾：只把「那一塊裝飾」截成透明圖，字不截
 *
 * 回傳的座標單位：
 *   · x/y/w/h：英吋（投影片 13.333 × 7.5）
 *   · fontSize / charSpacing / lineSpacing：pt
 *   · raster 工作的 clip：頁面 CSS px（交給 Playwright 截圖用）
 */
async (opts) => {
  opts = opts || {};
  const FONT = opts.fontFace || 'Microsoft YaHei UI';
  const SLIDE_W_IN = 13.333333;
  const SLIDE_PT = 960;
  const warnings = [];

  // ── 0. 字型對齊：量的時候就用 PPT 會用的字型，量到的換行才會跟 PPT 一樣 ─────────
  if (opts.forceFont !== false) {
    const st = document.createElement('style');
    st.id = '__h2p_font';
    st.textContent = `*:not(svg):not(svg *){font-family:"${FONT}" !important;}`;
    document.head.appendChild(st);
  }
  const noAnim = document.createElement('style');
  noAnim.textContent = '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}';
  document.head.appendChild(noAnim);
  try { await document.fonts.ready; } catch (e) {}
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));

  // ── 1. 找投影片 ─────────────────────────────────────────────────────────────
  let slides;
  if (opts.selector) {
    slides = [...document.querySelectorAll(opts.selector)];
  } else {
    const cand = [...document.querySelectorAll('body *')].filter(e => {
      const r = e.getBoundingClientRect();
      return r.width >= 400 && r.height > 0 && Math.abs(r.width / r.height - 16 / 9) < 0.02;
    });
    slides = cand.filter(e => !cand.some(o => o !== e && o.contains(e)));
  }
  if (!slides.length) return { error: '找不到 16:9 投影片元素（可用 --selector 指定，例如 .slide）' };
  if (opts.only && opts.only.length) slides = slides.filter((_, i) => opts.only.includes(i + 1));

  // ── 顏色：一律經 canvas 轉成 sRGB（Chrome 可能回 oklch()/color() 這類寫法）────────
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const colorCache = new Map();
  function parseColor(str) {
    if (!str || str === 'transparent') return { hex: '000000', a: 0 };
    if (colorCache.has(str)) return colorCache.get(str);
    let m = str.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$/);
    let out;
    if (m) {
      let a = m[4] === undefined ? 1 : (m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]));
      out = { hex: [m[1], m[2], m[3]].map(v => Math.round(+v).toString(16).padStart(2, '0')).join('').toUpperCase(), a };
    } else {
      cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = str; cx.fillRect(0, 0, 1, 1);
      const d = cx.getImageData(0, 0, 1, 1).data;
      out = { hex: [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase(), a: d[3] / 255 };
    }
    colorCache.set(str, out);
    return out;
  }
  const transp = (a) => Math.max(0, Math.min(100, Math.round((1 - a) * 100)));

  // ── 2. 偽元素（::before/::after）變成真元素，才量得到位置 ─────────────────────
  //    插入後若任何既有元素位置變了（例如 :first-child 規則被影響）→ 還原，列警告
  const pseudoStyle = document.createElement('style');
  pseudoStyle.textContent = '.__h2p-nb::before{content:none!important}.__h2p-na::after{content:none!important}';
  document.head.appendChild(pseudoStyle);
  function parseContent(c, el) {
    // 只處理字串與 attr()；counter()/url() 等回傳 null
    const toks = c.match(/"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|attr\([^)]*\)|\S+/g) || [];
    let out = '';
    for (const t of toks) {
      if (t[0] === '"' || t[0] === "'") out += t.slice(1, -1).replace(/\\(.)/g, '$1');
      else if (t.startsWith('attr(')) out += el.getAttribute(t.slice(5, -1).trim()) || '';
      else return null;
    }
    return out;
  }
  for (const slide of slides) {
    const els = [slide, ...slide.querySelectorAll('*')];
    for (const el of els) {
      const tg = el.tagName.toLowerCase();
      if (['img', 'svg', 'canvas', 'video', 'input', 'br', 'hr'].includes(tg) || el.closest('svg')) continue;
      for (const pseudo of ['::before', '::after']) {
        const ps = getComputedStyle(el, pseudo);
        const c = ps.content;
        if (!c || c === 'none' || c === 'normal' || ps.display === 'none') continue;
        const text = parseContent(c, el);
        if (text === null) { warnings.push(`偽元素 ${pseudo} 內容無法轉換（${c.slice(0, 40)}），該裝飾會缺`); continue; }
        const span = document.createElement('h2p-pseudo');
        for (let i = 0; i < ps.length; i++) {
          const p = ps[i];
          if (p === 'content') continue;
          span.style.setProperty(p, ps.getPropertyValue(p));
        }
        span.textContent = text;
        const before = [...slide.querySelectorAll('*')].map(e => [e, e.getBoundingClientRect()]);
        const cls = pseudo === '::before' ? '__h2p-nb' : '__h2p-na';
        el.classList.add(cls);
        if (pseudo === '::before') el.insertBefore(span, el.firstChild); else el.appendChild(span);
        const shifted = before.some(([e, r0]) => {
          const r = e.getBoundingClientRect();
          return Math.abs(r.left - r0.left) > 0.6 || Math.abs(r.top - r0.top) > 0.6 ||
                 Math.abs(r.width - r0.width) > 0.6 || Math.abs(r.height - r0.height) > 0.6;
        });
        if (shifted) {
          span.remove(); el.classList.remove(cls);
          warnings.push(`偽元素 ${pseudo}（${el.className || tg}）轉成真元素會推動版面，已跳過，該裝飾會缺`);
        }
      }
    }
  }

  // ── 3. 共用小工具 ────────────────────────────────────────────────────────────
  const EXEMPT = ['badge', 'pgnum', 'pnum', 'pagenum', 'footnote'];
  let uid = 0;
  const idOf = (el) => { if (!el.dataset.h2pId) el.dataset.h2pId = String(++uid); return el.dataset.h2pId; };
  const px = (v) => parseFloat(v) || 0;
  function nameOf(el) {
    const own = (typeof el.className === 'string' ? el.className : '').replace(/__h2p-n[ab]/g, '').trim().split(/\s+/).filter(Boolean);
    let n = el.tagName.toLowerCase() + (own.length ? '.' + own.join('.') : '');
    const low = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
    const hit = new Set();
    for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
      const c = low(typeof a.className === 'string' ? a.className : '');
      for (const t of EXEMPT) if (c.includes(t)) hit.add(t);
    }
    if (hit.size) n += ' [' + [...hit].join(',') + ']';
    return n.slice(0, 180);
  }
  const identityT = (t) => !t || t === 'none' || /^matrix\(1, 0, 0, 1, 0, 0\)$/.test(t);

  // ── 4. 逐頁量測 ─────────────────────────────────────────────────────────────
  const deck = { fontFace: FONT, slides: [], warnings };
  const range = document.createRange();

  for (let si = 0; si < slides.length; si++) {
    const slide = slides[si];
    const sr = slide.getBoundingClientRect();
    const cssW = slide.offsetWidth || sr.width;
    const k = sr.width / cssW;                    // 版面若被 transform 縮放，computed style 要乘 k
    const inPx = SLIDE_W_IN / sr.width;           // 視覺 px → 英吋
    const ptPx = SLIDE_PT / sr.width;             // 視覺 px → pt
    const X = (v) => +((v - sr.left) * inPx).toFixed(4);
    const Y = (v) => +((v - sr.top) * inPx).toFixed(4);
    const L = (v) => +(v * inPx).toFixed(4);
    const PT = (cssPx) => +(cssPx * k * ptPx).toFixed(2);
    const docRect = (r) => ({ x: r.left + scrollX, y: r.top + scrollY, width: r.width, height: r.height });
    const items = [];
    let ord = 0;
    const out = { index: si + 1, items, background: null };

    // 4-1 文字樣式
    //    半透明文字：底下是純色時，直接算成等效實心色，不用透明度。
    //    原因：LibreOffice「文字透明＋字距加大」同時出現會吃掉行尾的字（實測，只拿掉其一就正常）
    const bgCache = new Map();
    function solidBgUnder(el) {
      if (bgCache.has(el)) return bgCache.get(el);
      const layers = [];
      let res = null;
      for (let a = el; a; a = a.parentElement) {
        const acs = getComputedStyle(a);
        if (acs.backgroundImage && acs.backgroundImage !== 'none') { res = null; break; }
        const c = parseColor(acs.backgroundColor);
        if (c.a > 0) { layers.push(c); if (c.a >= 0.999) { res = true; break; } }
        if (a === slide) break;
      }
      if (res) {
        let rgb = [255, 255, 255];
        for (let i = layers.length - 1; i >= 0; i--) {
          const L = layers[i], v = [0, 2, 4].map(o => parseInt(L.hex.substr(o, 2), 16));
          rgb = rgb.map((b, j) => b * (1 - L.a) + v[j] * L.a);
        }
        res = rgb;
      }
      bgCache.set(el, res);
      return res;
    }
    function runStyle(cs, opacity, el) {
      const col = parseColor(cs.color);
      let fill = cs.webkitTextFillColor ? parseColor(cs.webkitTextFillColor) : col;
      const deco = cs.textDecorationLine || '';
      let alpha = fill.a * opacity;
      if (alpha < 0.999 && el) {
        const bg = solidBgUnder(el);
        if (bg) {
          const v = [0, 2, 4].map(o => parseInt(fill.hex.substr(o, 2), 16));
          fill = { hex: v.map((c, j) => Math.round(bg[j] * (1 - alpha) + c * alpha).toString(16).padStart(2, '0')).join('').toUpperCase(), a: 1 };
          alpha = 1;
        }
      }
      return {
        fontSize: PT(px(cs.fontSize)),
        bold: (parseInt(cs.fontWeight, 10) || 400) >= 600,
        light: (parseInt(cs.fontWeight, 10) || 400) <= 350,
        italic: cs.fontStyle === 'italic' || cs.fontStyle === 'oblique',
        color: fill.hex,
        alpha: +alpha.toFixed(3),
        underline: deco.includes('underline'),
        strike: deco.includes('line-through'),
        charSpacing: cs.letterSpacing && cs.letterSpacing !== 'normal' ? PT(px(cs.letterSpacing)) : 0,
        tt: cs.textTransform,
        fsCss: px(cs.fontSize) * k,
        lhCss: cs.lineHeight === 'normal' ? null : px(cs.lineHeight) * k,
      };
    }

    // 4-2 把一組文字節點量成「行」：逐字量座標，依瀏覽器實際換行分行
    function measureLines(segs, opacity) {
      const chars = [];
      for (const sg of segs) {
        if (sg.br) { chars.push({ br: true, r: sg.br.getBoundingClientRect() }); continue; }
        const tn = sg.node;
        const pcs = getComputedStyle(tn.parentElement);
        if (pcs.visibility !== 'visible') continue;
        const st = runStyle(pcs, sg.opacity !== undefined ? sg.opacity : opacity, tn.parentElement);
        const data = tn.data;
        for (let i = 0; i < data.length; i++) {
          let len = 1;
          const code = data.charCodeAt(i);
          if (code >= 0xd800 && code <= 0xdbff) len = 2;
          range.setStart(tn, i); range.setEnd(tn, Math.min(i + len, data.length));
          const rects = range.getClientRects();
          let ch = data.substr(i, len);
          i += len - 1;
          if (!rects.length) continue;
          const rc = rects[0];
          const ws = /\s/.test(ch);
          if (ws && rc.width < 0.1) continue;
          if (ws && ch !== '　') ch = ' ';     // 全形空白寬 1 字，不能換成半形空白
          if (st.tt === 'uppercase') ch = ch.toUpperCase();
          else if (st.tt === 'lowercase') ch = ch.toLowerCase();
          chars.push({ ch, l: rc.left, r: rc.right, t: rc.top, b: rc.bottom, st });
        }
      }
      const lines = [];
      let cur = null;
      for (const c of chars) {
        if (c.br) {
          if (cur) { lines.push(cur); cur = null; }
          else lines.push({ chars: [], t: c.r.top, b: c.r.bottom, empty: true });
          continue;
        }
        if (!cur) { cur = { chars: [c], t: c.t, b: c.b }; continue; }
        const last = cur.chars[cur.chars.length - 1];
        const newLine = c.t >= cur.b - 1 || (c.l < last.l - 2 && c.t > last.t + (last.b - last.t) * 0.5);
        if (newLine) { lines.push(cur); cur = { chars: [c], t: c.t, b: c.b }; }
        else { cur.chars.push(c); cur.t = Math.min(cur.t, c.t); cur.b = Math.max(cur.b, c.b); }
      }
      if (cur) lines.push(cur);
      // 行首行尾空白去掉
      for (const ln of lines) {
        while (ln.chars.length && ln.chars[0].ch === ' ') ln.chars.shift();
        while (ln.chars.length && ln.chars[ln.chars.length - 1].ch === ' ') ln.chars.pop();
      }
      const real = lines.filter(ln => ln.chars.length || ln.empty);
      if (!real.some(ln => ln.chars.length)) return null;
      return real;
    }

    // 4-3 行 → PPT 段落（每行一段，run 依樣式合併）
    function linesToParas(lines) {
      const paras = [];
      for (let i = 0; i < lines.length; i++) {
        const ln = lines[i];
        const runs = [];
        for (const c of ln.chars) {
          const last = runs[runs.length - 1];
          if (last && last.st === c.st) last.text += c.ch;
          else runs.push({ text: c.ch, st: c.st });
        }
        const fsMax = ln.chars.length ? Math.max(...ln.chars.map(c => c.st.fsCss)) : null;
        const lh = ln.chars.length ? Math.max(...ln.chars.map(c => c.st.lhCss || c.st.fsCss * 1.32)) : null;
        paras.push({
          runs: runs.map(r => ({
            text: r.text, fontSize: r.st.fontSize, bold: r.st.bold, light: r.st.light, italic: r.st.italic,
            color: r.st.color, alpha: r.st.alpha, underline: r.st.underline, strike: r.st.strike,
            charSpacing: r.st.charSpacing,
          })),
          top: ln.t, bottom: ln.b, fsCss: fsMax, lhCss: lh, empty: !ln.chars.length,
          left: ln.chars.length ? Math.min(...ln.chars.map(c => c.l)) : null,
          right: ln.chars.length ? Math.max(...ln.chars.map(c => c.r)) : null,
        });
      }
      // 空行沿用上一行的字級
      for (let i = 0; i < paras.length; i++) {
        if (paras[i].empty) {
          const ref = paras[i - 1] || paras.find(p => !p.empty);
          paras[i].fsCss = ref ? ref.fsCss : 16; paras[i].lhCss = ref ? ref.lhCss : 21;
          paras[i].runs = [{ text: '', fontSize: ref && ref.runs[0] ? ref.runs[0].fontSize : 12 }];
        }
      }
      return paras;
    }

    // 4-4 對齊判斷：多行看左右邊緣哪邊整齊；單行看 CSS
    function alignOf(paras, cs) {
      const real = paras.filter(p => !p.empty);
      const ta = cs.textAlign;
      const cssAlign = ta === 'center' ? 'center' : (ta === 'right' || ta === 'end') ? 'right' : 'left';
      if (real.length < 2) return cssAlign;
      const spread = (arr) => Math.max(...arr) - Math.min(...arr);
      const ls = spread(real.map(p => p.left)), rs = spread(real.map(p => p.right));
      const cs2 = spread(real.map(p => (p.left + p.right) / 2));
      if (ls <= 1.5) return 'left';
      if (rs <= 1.5) return 'right';
      if (cs2 <= 1.5) return 'center';
      return cssAlign;
    }

    // 4-5 段落 → 文字框 item
    //    同一行中間夾了別的元素（標籤、徽章、分隔點）→ 字與字之間有明顯空位。
    //    這種行不能併成一段（空位會被擠掉、兩邊的字疊在一起），改成每一塊各自一個文字框。
    function splitClusters(lines, justify) {
      let gapped = false;
      const out = [];
      for (const ln of lines) {
        if (!ln.chars.length) { out.push([ln]); continue; }
        const groups = [[ln.chars[0]]];
        for (let i = 1; i < ln.chars.length; i++) {
          const a = ln.chars[i - 1], b = ln.chars[i];
          const gap = b.l - a.r;
          // 瀏覽器相鄰兩個字的外框是貼齊的（空白字元也有自己的框），出現空隙＝中間有 margin/padding/別的元素
          // 實例：原門檻 0.6em 太寬，分隔線兩側 16px 空隙沒偵測到，字被擠在一起
          const lim = 2 + (a.st.charSpacing ? a.st.charSpacing / ptPx : 0) + (justify ? 0.5 : 0.15) * Math.max(a.st.fsCss, b.st.fsCss);
          if (gap > lim) { groups.push([b]); gapped = true; }
          else groups[groups.length - 1].push(b);
        }
        out.push(groups.map(g => {
          while (g.length && g[g.length - 1].ch === ' ') g.pop();
          while (g.length && g[0].ch === ' ') g.shift();
          return { chars: g, t: Math.min(...g.map(c => c.t)), b: Math.max(...g.map(c => c.b)) };
        }).filter(g => g.chars.length));
      }
      return gapped ? out : null;
    }
    function emitText(lines, cs, base) {
      const parts = splitClusters(lines, cs.textAlign === 'justify');
      if (!parts) { textItem(linesToParas(lines), cs, base); return linesToParas(lines); }
      // 有空位的段落：每一行的每一塊各自成框（保留瀏覽器上的位置）
      for (const grp of parts) for (const piece of grp) {
        if (!piece.chars || !piece.chars.length) continue;
        textItem(linesToParas([piece]), { textAlign: 'left' }, Object.assign({}, base, { ord: ord++ }));
      }
      return linesToParas(lines);
    }
    function textItem(paras, cs, base, extra) {
      const real = paras.filter(p => !p.empty);
      const left = Math.min(...real.map(p => p.left));
      const right = Math.max(...real.map(p => p.right));
      const top = Math.min(...paras.map(p => p.top));
      const bottom = Math.max(...paras.map(p => p.bottom));
      const align = alignOf(paras, cs);
      const w = right - left;
      const slack = Math.max(6, w * 0.04);
      let x0 = left, x1 = right;
      if (align === 'left') x1 += slack;
      else if (align === 'right') x0 -= slack;
      else { x0 -= slack / 2; x1 += slack / 2; }
      // 行距：相鄰兩行的實際距離最準；最後一行沿用前一行，只有一行就用 CSS line-height
      for (let i = 0; i < paras.length; i++) {
        const nx = paras[i + 1];
        let pitch = nx ? (nx.top - paras[i].top) : null;
        if (!pitch || pitch <= 0) pitch = paras[i - 1] && paras[i - 1].pitchPx ? paras[i - 1].pitchPx : (paras[i].lhCss || paras[i].fsCss * 1.32);
        paras[i].pitchPx = pitch;
      }
      const lines = paras.map(p => ({
        runs: p.runs, lineSpacing: +(p.pitchPx * ptPx).toFixed(2),
        fsPt: +((p.fsCss || 16) * ptPx).toFixed(2), contentTopIn: +((p.top - sr.top) * inPx).toFixed(4),
      }));
      items.push(Object.assign({
        t: 'text', x: X(x0), y: Y(top), w: L(x1 - x0), h: L(bottom - top),
        inkLeft: X(left), inkRight: X(right), align, lines,
      }, base, extra || {}));
    }

    // 4-6 收集一個元素「自己的」文字（文字節點＋無底色的行內子元素），回傳被吃掉的子元素
    function isPlainInline(ch, ccs) {
      if (ccs.display !== 'inline' && ccs.display !== 'contents') return false;
      const tg = ch.tagName.toLowerCase();
      if (['img', 'svg', 'canvas', 'video', 'iframe', 'table', 'input', 'button', 'select', 'textarea'].includes(tg)) return false;
      if (parseColor(ccs.backgroundColor).a > 0 || ccs.backgroundImage !== 'none') return false;
      if (px(ccs.borderTopWidth) + px(ccs.borderRightWidth) + px(ccs.borderBottomWidth) + px(ccs.borderLeftWidth) > 0) return false;
      if (!identityT(ccs.transform) || ccs.position === 'absolute' || ccs.position === 'fixed') return false;
      return true;
    }
    function ownText(el) {
      const segs = [], consumed = new Set(), pending = [];
      let has = false;
      (function walk(node, top) {
        for (const ch of node.childNodes) {
          if (ch.nodeType === 3) { segs.push({ node: ch }); if (/\S/.test(ch.data)) has = true; }
          else if (ch.nodeType === 1) {
            const tg = ch.tagName.toLowerCase();
            if (tg === 'br') { segs.push({ br: ch }); if (top) consumed.add(ch); continue; }
            const ccs = getComputedStyle(ch);
            if (ccs.display === 'none') { if (top) consumed.add(ch); continue; }
            if (isPlainInline(ch, ccs)) { if (top) consumed.add(ch); walk(ch, false); }
            else if (!top) pending.push(ch);
          }
        }
      })(el, true);
      return has ? { segs, consumed, pending } : { segs: null, consumed, pending };
    }
    // 表格 cell 用：所有子孫文字都算（區塊子元素自然換行）
    function deepText(el) {
      const segs = [];
      let has = false;
      (function walk(node) {
        for (const ch of node.childNodes) {
          if (ch.nodeType === 3) { segs.push({ node: ch }); if (/\S/.test(ch.data)) has = true; }
          else if (ch.nodeType === 1) {
            if (ch.tagName.toLowerCase() === 'br') { segs.push({ br: ch }); continue; }
            if (getComputedStyle(ch).display === 'none') continue;
            walk(ch);
          }
        }
      })(el);
      return has ? segs : null;
    }

    // 4-7 裝飾：底色、框線、圓角、陰影 → 原生 shape；做不出來的 → 截透明圖
    function parseShadow(s) {
      if (!s || s === 'none') return null;
      const first = s.split(/,(?![^(]*\))/)[0].trim();
      const colM = first.match(/rgba?\([^)]*\)|#[0-9a-f]{3,8}|oklch\([^)]*\)|color\([^)]*\)/i);
      const rest = first.replace(colM ? colM[0] : '', '').trim();
      const inset = /inset/.test(rest);
      const nums = rest.replace('inset', '').trim().split(/\s+/).map(px);
      const [ox = 0, oy = 0, blur = 0, spread = 0] = nums;
      const col = parseColor(colM ? colM[0] : 'rgba(0,0,0,0.3)');
      return { inset, ox: ox * k, oy: oy * k, blur: blur * k, spread: spread * k, color: col.hex, alpha: col.a };
    }
    function decoration(el, cs, r, base, opacity, isSlide) {
      const bg = parseColor(cs.backgroundColor);
      const hasBgImg = cs.backgroundImage && cs.backgroundImage !== 'none';
      const sides = ['Top', 'Right', 'Bottom', 'Left'].map(s => ({
        w: px(cs['border' + s + 'Width']) * k, style: cs['border' + s + 'Style'], color: parseColor(cs['border' + s + 'Color']),
      }));
      sides.forEach(sd => { if (sd.style === 'none' || sd.style === 'hidden' || sd.color.a === 0) sd.w = 0; });
      const hasBorder = sides.some(sd => sd.w > 0);
      const radii = ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'].map(c => px(cs['border' + c + 'Radius'].split(' ')[0]) * k);
      const uniR = radii.every(v => Math.abs(v - radii[0]) < 0.5);
      const sh = parseShadow(cs.boxShadow);
      const uniB = hasBorder && sides.every(sd => Math.abs(sd.w - sides[0].w) < 0.3 && sd.style === sides[0].style && sd.color.hex === sides[0].color.hex && Math.abs(sd.color.a - sides[0].color.a) < 0.01);
      if (!(bg.a > 0) && !hasBorder && !hasBgImg && !sh) return;
      const oddBorder = sides.some(sd => sd.w > 0 && !['solid', 'dashed', 'dotted'].includes(sd.style));
      const needRaster = hasBgImg || cs.filter !== 'none' || (cs.backdropFilter && cs.backdropFilter !== 'none') ||
        cs.clipPath !== 'none' || (cs.maskImage && cs.maskImage !== 'none') || !uniR ||
        (hasBorder && !uniB && radii[0] > 0) || oddBorder || (sh && (sh.inset || sh.spread !== 0));
      if (needRaster) {
        let ext = 0;
        if (sh && !sh.inset) ext = Math.abs(sh.ox) + Math.abs(sh.oy) + sh.blur + Math.max(0, sh.spread);
        const rr = { left: r.left - ext, top: r.top - ext, width: r.width + ext * 2, height: r.height + ext * 2 };
        const clipL = Math.max(rr.left, sr.left), clipT = Math.max(rr.top, sr.top);
        const clipR = Math.min(rr.left + rr.width, sr.right), clipB = Math.min(rr.top + rr.height, sr.bottom);
        if (clipR - clipL < 1 || clipB - clipT < 1) return;
        const job = Object.assign({ t: 'raster', mode: 'self', id: idOf(el), x: X(clipL), y: Y(clipT), w: L(clipR - clipL), h: L(clipB - clipT),
          clip: docRect({ left: clipL, top: clipT, width: clipR - clipL, height: clipB - clipT }), transparency: 0 }, base);
        if (isSlide) { out.background = job; } else items.push(job);
        return;
      }
      if (isSlide && bg.a > 0 && !hasBorder) { out.background = { color: bg.hex }; return; }
      const R = radii[0];
      const minWH = Math.min(r.width, r.height);
      let shape = 'rect', radius = 0;
      if (R > 0.5) {
        if (R >= minWH / 2 - 0.5 && Math.abs(r.width - r.height) < 1) shape = 'ellipse';
        else { shape = 'roundRect'; radius = Math.min(R, minWH / 2); }
      }
      const shadow = sh ? {
        type: 'outer', blur: +(sh.blur * ptPx * 0.5).toFixed(2), offset: +(Math.hypot(sh.ox, sh.oy) * ptPx).toFixed(2),
        angle: Math.round(((Math.atan2(sh.oy, sh.ox) * 180 / Math.PI) + 360) % 360), color: sh.color, opacity: +(sh.alpha * opacity).toFixed(3),
      } : null;
      if (bg.a > 0 || uniB || (sh && !hasBorder)) {
        let x0 = r.left, y0 = r.top, w0 = r.width, h0 = r.height, line = null;
        if (uniB) {
          const bw = sides[0].w;
          x0 += bw / 2; y0 += bw / 2; w0 -= bw; h0 -= bw;
          line = { color: sides[0].color.hex, transparency: transp(sides[0].color.a * opacity), widthPt: +(bw * ptPx).toFixed(2),
            dash: sides[0].style === 'dashed' ? 'dash' : sides[0].style === 'dotted' ? 'sysDot' : 'solid' };
        }
        items.push(Object.assign({
          t: 'shape', shape, x: X(x0), y: Y(y0), w: L(w0), h: L(h0), radius: L(Math.max(0, radius - (uniB ? sides[0].w / 2 : 0))),
          fill: bg.a > 0 ? { color: bg.hex, transparency: transp(bg.a * opacity) } : null, line, shadow,
        }, base));
      }
      if (hasBorder && !uniB) {
        const bars = [
          [sides[0], r.left, r.top, r.width, sides[0].w],
          [sides[1], r.right - sides[1].w, r.top, sides[1].w, r.height],
          [sides[2], r.left, r.bottom - sides[2].w, r.width, sides[2].w],
          [sides[3], r.left, r.top, sides[3].w, r.height],
        ];
        for (const [sd, bx, by, bw, bh] of bars) {
          if (!(sd.w > 0)) continue;
          if (sd.style === 'solid') {
            items.push(Object.assign({ t: 'shape', shape: 'rect', x: X(bx), y: Y(by), w: L(bw), h: L(bh),
              fill: { color: sd.color.hex, transparency: transp(sd.color.a * opacity) }, line: null }, base, { name: base.name + ' border' }));
          } else {
            const horiz = bw >= bh;
            items.push(Object.assign({ t: 'line', x: X(horiz ? bx : bx + bw / 2), y: Y(horiz ? by + bh / 2 : by), w: L(horiz ? bw : 0), h: L(horiz ? 0 : bh),
              line: { color: sd.color.hex, transparency: transp(sd.color.a * opacity), widthPt: +(sd.w * ptPx).toFixed(2), dash: sd.style === 'dashed' ? 'dash' : 'sysDot' } }, base));
          }
        }
      }
    }

    // 4-8 圖片
    function imageItem(el, cs, r, base, opacity) {
      const src = el.currentSrc || el.src || '';
      const radii = ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'].map(c => px(cs['border' + c + 'Radius']));
      const fit = cs.objectFit;
      const centered = /^50% 50%$/.test(cs.objectPosition);
      const nw = el.naturalWidth, nh = el.naturalHeight;
      // 原圖直接嵌入（data URI 或本機 file://），保留原始解析度；有圓角/濾鏡/非置中裁切才截圖
      const local = src.startsWith('data:image/') || (src.startsWith('file://') && !/\.svg(\?|#|$)/i.test(src));
      const simple = local && !/svg/.test(src.slice(0, 30)) && radii.every(v => v < 0.5) &&
        cs.filter === 'none' && identityT(cs.transform) && nw > 0 && nh > 0 &&
        (fit === 'fill' || ((fit === 'cover' || fit === 'contain') && centered));
      const clipL = Math.max(r.left, sr.left), clipT = Math.max(r.top, sr.top);
      const clipR = Math.min(r.right, sr.right), clipB = Math.min(r.bottom, sr.bottom);
      if (clipR - clipL < 1 || clipB - clipT < 1) return;
      if (simple && clipL === r.left && clipT === r.top && clipR === r.right && clipB === r.bottom) {
        items.push(Object.assign({ t: 'image', data: src, x: X(r.left), y: Y(r.top), w: L(r.width), h: L(r.height),
          natW: nw, natH: nh, fit, transparency: transp(opacity) }, base));
      } else {
        // 照片（jpg/webp 來源、沒有圓角）截成 JPEG；PNG 截照片檔案會大 3–5 倍（實測一份 42 頁照片多的簡報 47MB）
        const isPhoto = /^data:image\/(jpe?g|webp)/.test(src) || /\.(jpe?g|webp)(\?|#|$)/i.test(src);
        const jpeg = isPhoto && radii.every(v => v < 0.5);
        items.push(Object.assign({ t: 'raster', mode: 'self', id: idOf(el), jpeg, x: X(clipL), y: Y(clipT), w: L(clipR - clipL), h: L(clipB - clipT),
          clip: docRect({ left: clipL, top: clipT, width: clipR - clipL, height: clipB - clipT }), transparency: transp(opacity) }, base));
      }
    }

    // 4-9 表格：合併邊框、無間距 → 原生 table；其他 → 當一般元素處理
    function tableItem(tbl, cs, r, base, opacity) {
      // 列與列（或欄與欄）之間有間距 = 設計成一條條分開的卡片，不是表格 → 當一般元素處理
      if (cs.borderCollapse !== 'collapse' && cs.borderSpacing.split(' ').some(v => px(v) > 2)) return false;
      const cells = [...tbl.querySelectorAll('tr')].filter(tr => tr.closest('table') === tbl)
        .flatMap(tr => [...tr.children].filter(c => /^(td|th)$/i.test(c.tagName)));
      if (!cells.length) return false;
      const cluster = (vals) => { const s = [...vals].sort((a, b) => a - b); const o = []; for (const v of s) if (!o.length || v - o[o.length - 1] > 1.5) o.push(v); return o; };
      const rects = cells.map(c => c.getBoundingClientRect());
      const xs = cluster(rects.flatMap(q => [q.left, q.right]));
      const ys = cluster(rects.flatMap(q => [q.top, q.bottom]));
      const idx = (arr, v) => { let bi = 0, bd = 1e9; arr.forEach((a, i) => { const d = Math.abs(a - v); if (d < bd) { bd = d; bi = i; } }); return bi; };
      const rows = ys.slice(0, -1).map(() => []);
      const overlay = [];
      const effBg = (c) => {
        for (let e = c; e && e !== tbl.parentElement; e = e.parentElement) {
          const b = parseColor(getComputedStyle(e).backgroundColor);
          if (b.a > 0) return b;
          if (e === tbl) break;
        }
        return null;
      };
      cells.forEach((c, i) => {
        const q = rects[i];
        const c0 = idx(xs, q.left), c1 = idx(xs, q.right), r0 = idx(ys, q.top), r1 = idx(ys, q.bottom);
        if (c1 <= c0 || r1 <= r0) return;
        const ccs = getComputedStyle(c);
        const tr = c.parentElement, trcs = getComputedStyle(tr);
        const side = (s) => {
          let w = px(ccs['border' + s + 'Width']) * k, st = ccs['border' + s + 'Style'], col = parseColor(ccs['border' + s + 'Color']);
          if (!(w > 0) && (s === 'Top' || s === 'Bottom')) { w = px(trcs['border' + s + 'Width']) * k; st = trcs['border' + s + 'Style']; col = parseColor(trcs['border' + s + 'Color']); }
          if (!(w > 0) || st === 'none' || st === 'hidden' || col.a === 0) return { type: 'none' };
          return { type: st === 'dashed' || st === 'dotted' ? 'dash' : 'solid', pt: +(w * ptPx).toFixed(2), color: col.hex };
        };
        // 複雜內容（有自己底色/框線的子元素、圖片）→ 格子留空，內容疊在表格上面
        const complex = [...c.querySelectorAll('*')].some(d => {
          const dcs = getComputedStyle(d);
          if (dcs.display === 'none') return false;
          if (/^(img|svg|canvas|table|h2p-pseudo)$/i.test(d.tagName)) return true;
          return parseColor(dcs.backgroundColor).a > 0 || dcs.backgroundImage !== 'none' ||
            px(dcs.borderTopWidth) + px(dcs.borderBottomWidth) + px(dcs.borderLeftWidth) + px(dcs.borderRightWidth) > 0 ||
            dcs.position === 'absolute';
        });
        const bgc = effBg(c);
        const pad = [px(ccs.paddingTop), px(ccs.paddingRight), px(ccs.paddingBottom), px(ccs.paddingLeft)].map(v => v * k);
        const cell = {
          r0, c0, colspan: c1 - c0, rowspan: r1 - r0,
          fill: bgc ? { color: bgc.hex, transparency: transp(bgc.a * opacity) } : null,
          border: [side('Top'), side('Right'), side('Bottom'), side('Left')],
          marginIn: pad.map(v => +(v * inPx).toFixed(4)),
          valign: ccs.verticalAlign === 'middle' ? 'middle' : ccs.verticalAlign === 'bottom' ? 'bottom' : 'top',
          lines: null, align: 'left',
        };
        if (!complex) {
          const segs = deepText(c);
          const lns = segs ? measureLines(segs, opacity) : null;
          if (lns) {
            const paras = linesToParas(lns);
            for (let j = 0; j < paras.length; j++) {
              const nx = paras[j + 1];
              let pitch = nx ? nx.top - paras[j].top : null;
              if (!pitch || pitch <= 0) pitch = paras[j - 1] && paras[j - 1].pitchPx ? paras[j - 1].pitchPx : (paras[j].lhCss || paras[j].fsCss * 1.32);
              paras[j].pitchPx = pitch;
            }
            cell.align = alignOf(paras, ccs);
            cell.lines = paras.map(p => ({ runs: p.runs, lineSpacing: +(p.pitchPx * ptPx).toFixed(2) }));
            cell.name = nameOf(c);
            // 垂直位置：一律靠上，上邊距直接用「瀏覽器量到的第一行位置」回推（PPT 把行距全放在字上方，
            // 字身頂端 = 行頂 + 行距 − 1.208 × 字級，實測 24 組吻合）
            const f = paras.find(p => !p.empty) || paras[0];
            const S = f.pitchPx, fs = f.fsCss || 16;
            const blockH = paras.reduce((a, p) => a + p.pitchPx, 0);
            let mT = (f.top - q.top) - (S - 1.208 * fs);
            mT = Math.max(0, mT);
            let mB = Math.max(0, Math.min(pad[2], (q.bottom - q.top) - mT - blockH));
            // 水平：右（置中時兩側）讓出一點寬度，避免 PPT 在行尾多折一行
            const inkW = Math.max(...paras.filter(p => !p.empty).map(p => p.right)) - Math.min(...paras.filter(p => !p.empty).map(p => p.left));
            const slack = Math.max(3, inkW * 0.02);
            let mL = pad[3], mR = pad[1];
            if (cell.align === 'left') mR = Math.max(0, mR - slack);
            else if (cell.align === 'right') mL = Math.max(0, mL - slack);
            else { mL = Math.max(0, mL - slack / 2); mR = Math.max(0, mR - slack / 2); }
            cell.marginIn = [mT, mR, mB, mL].map(v => +(v * inPx).toFixed(4));
            cell.valign = 'top';
          }
        } else {
          overlay.push(c);
        }
        rows[r0].push(cell);
      });
      rows.forEach(rw => rw.sort((a, b) => a.c0 - b.c0));
      items.push(Object.assign({
        t: 'table', x: X(xs[0]), y: Y(ys[0]), w: L(xs[xs.length - 1] - xs[0]),
        colW: xs.slice(1).map((v, i) => L(v - xs[i])), rowH: ys.slice(1).map((v, i) => L(v - ys[i])), rows,
      }, base));
      // 複雜 cell 的內容：當一般元素畫在表格上面；名字帶 tablecell（qc.py 以表格門檻 14pt 檢查）
      for (const c of overlay) {
        for (const ch of c.childNodes) {
          if (ch.nodeType === 1) visit(ch, { opacity, z: base.z, posd: base.posd, cellTag: true, above: 1 });
        }
        const own = ownText(c);
        if (own.segs) {
          const lns = measureLines(own.segs, opacity);
          if (lns) emitText(lns, getComputedStyle(c), Object.assign({}, base, { ord: ord++, above: 1, isText: 1, name: nameOf(c) + ' tablecell' }));
        }
      }
      return true;
    }

    // 4-10 清單項目符號（::marker 量不到，自己補）
    function markerItem(el, cs, paras, base) {
      const lst = cs.listStyleType;
      if (cs.display !== 'list-item' || !lst || lst === 'none' || cs.listStyleImage !== 'none') return;
      const first = paras.find(p => !p.empty);
      if (!first) return;
      let sym = '•';
      if (lst === 'circle') sym = '◦';
      else if (lst === 'square') sym = '▪';
      else if (/decimal|number/.test(lst)) {
        const sibs = [...el.parentElement.children].filter(e => getComputedStyle(e).display === 'list-item');
        const start = parseInt(el.parentElement.getAttribute('start') || '1', 10);
        sym = (start + sibs.indexOf(el)) + '.';
      }
      const mcs = getComputedStyle(el, '::marker');
      const col = parseColor(mcs.color || cs.color);
      const fsPx = px(mcs.fontSize || cs.fontSize) * k;
      cx.font = `${fsPx}px "${FONT}"`;
      const mw = cx.measureText(sym + ' ').width;
      const inside = cs.listStylePosition === 'inside';
      const left = inside ? first.left - mw : first.left - mw - fsPx * 0.3;
      items.push(Object.assign({}, base, {
        t: 'text', x: X(left - 2), y: Y(first.top), w: L(mw + 6), h: L(first.bottom - first.top), align: 'left',
        lines: [{ runs: [{ text: sym, fontSize: PT(px(mcs.fontSize || cs.fontSize)), color: col.hex, alpha: col.a, bold: false }],
          lineSpacing: +(((first.lhCss || first.fsCss * 1.32)) * ptPx).toFixed(2), fsPt: +(fsPx * ptPx).toFixed(2) }],
        name: base.name + ' marker', isText: 1,
      }));
    }

    // 4-11 主走訪
    function visit(el, inh) {
      const cs = getComputedStyle(el);
      if (cs.display === 'none') return;
      const tg = el.tagName.toLowerCase();
      if (['script', 'style', 'template', 'noscript', 'head', 'meta', 'link'].includes(tg)) return;
      const opacity = inh.opacity * (parseFloat(cs.opacity) || 0);
      if (opacity < 0.01) return;
      let z = inh.z, posd = inh.posd;
      if (cs.position !== 'static') { posd = 1; if (cs.zIndex !== 'auto') z = parseInt(cs.zIndex, 10) || 0; }
      const r = el.getBoundingClientRect();
      const visible = cs.visibility === 'visible';
      const cellTag = inh.cellTag || tg === 'td' || tg === 'th';
      const baseName = nameOf(el) + (cellTag ? ' tablecell' : '');
      const base = { z, posd, ord: ord++, above: inh.above || 0, name: baseName };
      const isSlide = el === slide;

      // 整塊截圖（連字一起）：SVG、canvas、有旋轉／變形的元素
      if (!isSlide && (['svg', 'canvas', 'video', 'iframe', 'object', 'embed'].includes(tg) || !identityT(cs.transform))) {
        if (!visible) return;
        let L0 = r.left, T0 = r.top, R0 = r.right, B0 = r.bottom;
        for (const d of el.querySelectorAll('*')) { const q = d.getBoundingClientRect(); if (q.width && q.height) { L0 = Math.min(L0, q.left); T0 = Math.min(T0, q.top); R0 = Math.max(R0, q.right); B0 = Math.max(B0, q.bottom); } }
        L0 = Math.max(L0, sr.left); T0 = Math.max(T0, sr.top); R0 = Math.min(R0, sr.right); B0 = Math.min(B0, sr.bottom);
        if (R0 - L0 < 1 || B0 - T0 < 1) return;
        if (el.querySelector('*') && /\S/.test(el.textContent || '') && tg !== 'svg') warnings.push(`第 ${si + 1} 頁：${baseName} 有旋轉/變形，連文字一起轉成圖片（不能改字）`);
        items.push(Object.assign({ t: 'raster', mode: 'all', id: idOf(el), x: X(L0), y: Y(T0), w: L(R0 - L0), h: L(B0 - T0),
          clip: docRect({ left: L0, top: T0, width: R0 - L0, height: B0 - T0 }), transparency: transp(opacity) }, base));
        return;
      }
      if (tg === 'img') { if (visible && r.width > 0 && r.height > 0) imageItem(el, cs, r, base, opacity); return; }
      if (tg === 'table' && visible) {
        decoration(el, cs, r, base, opacity, false);
        if (tableItem(el, cs, r, Object.assign({}, base, { ord: ord++ }), opacity)) return;
      }
      if (tg === 'br' || tg === 'hr' && !visible) return;

      if (visible && r.width > 0 && r.height > 0) decoration(el, cs, r, base, opacity, isSlide);

      const own = ownText(el);
      if (own.segs) {
        const lns = measureLines(own.segs, opacity);
        if (lns) {
          const tb = Object.assign({}, base, { ord: ord++, isText: 1 });
          const paras = emitText(lns, cs, tb);
          markerItem(el, cs, paras, tb);
        }
      }
      const kids = { opacity, z, posd, cellTag, above: inh.above };
      for (const ch of el.children) if (!own.consumed.has(ch)) visit(ch, kids);
      for (const p of own.pending) visit(p, kids);
    }

    visit(slide, { opacity: 1, z: 0, posd: 0, above: 0 });

    // 繪製順序：z-index → 表格上的疊加層 → 已定位元素 → 先底色後文字 → 文件順序
    items.sort((a, b) => (a.z - b.z) || ((a.above || 0) - (b.above || 0)) || (a.posd - b.posd) || ((a.isText || 0) - (b.isText || 0)) || (a.ord - b.ord));
    deck.slides.push(out);
  }
  return deck;
}
