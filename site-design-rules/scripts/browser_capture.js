// browser_capture.js - measure the RENDERED home page from inside a browser tab.
//
// Run the whole file as one expression in the page (a browser automation
// "run JavaScript" tool, or paste into DevTools console). It returns a compact
// JSON string (usually 10-30 KB). Save that string as capture.json and run:
//     python3 scripts/extract_design.py capture.json
//
// Why this exists: many sites build styles at runtime (CSS-in-JS, Tailwind,
// Framer, Webflow) or block scripted fetches. The browser sees what visitors see.
// It reads the page only; it changes nothing and sends nothing anywhere.
// The tool must await the result (top-level await): it re-downloads stylesheets
// the browser will not let scripts read (cross-origin CDNs) to find variables.
await (async () => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const els = Array.from(document.body.querySelectorAll('*')).slice(0, 6000);
  // Some sites scroll inside a container, so the document height alone can read as one screen
  let maxBottom = 0;
  for (const el of els) { const b = el.getBoundingClientRect().bottom + window.scrollY; if (b > maxBottom) maxBottom = b; }
  const docH = Math.max(document.documentElement.scrollHeight, maxBottom, vh);
  const LIMIT_Y = Math.min(docH, vh * 8);           // measure the first ~8 screens

  // Cookie banners, modals and chat widgets are not the brand's page: leave them out
  const OVERLAY_RX = /(^|[\s_-])(cookie|consent|onetrust|didomi|truste|gdpr|modal|popup|pop-up|intercom|drift|livechat|chat-widget|overlay)/i;
  const ovCache = new Map();
  const inOverlay = (el) => {
    const chain = [];
    let res = false;
    for (let n = el; n && n !== document.body && n.nodeType === 1; n = n.parentElement) {
      if (ovCache.has(n)) { res = ovCache.get(n); break; }
      chain.push(n);
      const st = getComputedStyle(n);
      const idc = (n.id || '') + ' ' + (typeof n.className === 'string' ? n.className : '');
      if (n.getAttribute('role') === 'dialog' || n.getAttribute('aria-modal') === 'true' || OVERLAY_RX.test(idc) ||
          (st.position === 'fixed' && !n.matches('header, nav, [role=banner]') && !n.querySelector('nav'))) { res = true; break; }
    }
    for (const n of chain) ovCache.set(n, res);
    return res;
  };

  // ---- color normalization through a 1x1 canvas (handles oklch, named, etc.)
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const cache = new Map();
  const norm = (c) => {
    if (!c) return null;
    if (cache.has(c)) return cache.get(c);
    let out = null;
    try {
      cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
      const d = cx.getImageData(0, 0, 1, 1).data;
      const a = Math.round((d[3] / 255) * 100) / 100;
      const hex = '#' + [d[0], d[1], d[2]].map(x => x.toString(16).padStart(2, '0')).join('');
      out = { hex, a };
    } catch (e) { out = null; }
    cache.set(c, out);
    return out;
  };
  const visible = (el, r) => {
    if (!r || r.width < 1 || r.height < 1) return false;
    if (inOverlay(el)) return false;
    const s = getComputedStyle(el);
    return s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05;
  };
  const effBg = (el) => {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const c = norm(getComputedStyle(n).backgroundColor);
      if (c && c.a > 0.5) return c.hex;
    }
    return norm(getComputedStyle(document.documentElement).backgroundColor)?.a > 0.5
      ? norm(getComputedStyle(document.documentElement).backgroundColor).hex : '#ffffff';
  };
  // Text drawn over a photo or video: its background color alone says nothing about contrast
  const overMedia = (el) => {
    const r = el.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    if (y < 0 || y > vh || x < 0 || x > vw || !document.elementsFromPoint) return undefined;
    return document.elementsFromPoint(x, y).some(n => /^(IMG|VIDEO|PICTURE|CANVAS)$/.test(n.tagName) ||
      (getComputedStyle(n).backgroundImage.includes('url(') && n !== document.body)) || undefined;
  };
  const pick = (el) => {
    if (!el) return null;
    const s = getComputedStyle(el);
    return {
      overMedia: overMedia(el),
      font: s.fontFamily.slice(0, 120), size: s.fontSize, weight: s.fontWeight,
      lineHeight: s.lineHeight, tracking: s.letterSpacing, transform: s.textTransform,
      color: norm(s.color)?.hex, bg: effBg(el), radius: s.borderRadius,
      padding: s.padding, shadow: s.boxShadow === 'none' ? undefined : s.boxShadow.slice(0, 100),
      border: s.borderTopWidth !== '0px' ? `${s.borderTopWidth} ${s.borderTopStyle} ${norm(s.borderTopColor)?.hex}` : undefined,
      blend: s.mixBlendMode !== 'normal' ? s.mixBlendMode : undefined,
      gradientText: (s.webkitBackgroundClip === 'text' || s.backgroundClip === 'text') && s.backgroundImage !== 'none'
        ? s.backgroundImage.slice(0, 160) : undefined,
    };
  };
  // The style that carries the most body text, not just the first <p> (often a hero subtitle)
  const modeStyle = (sel) => {
    const tally = new Map();
    for (const el of document.querySelectorAll(sel)) {
      if (el.closest('header, nav, footer')) continue;
      const r = el.getBoundingClientRect();
      if (!visible(el, r)) continue;
      const n = (el.innerText || '').trim().length;
      if (n < 40) continue;
      const s = getComputedStyle(el);
      if (parseFloat(s.fontSize) < 12.5 || /^[*†‡]/.test((el.innerText || '').trim())) continue;  // footnotes, legal
      const k = `${s.fontFamily}|${s.fontSize}|${s.fontWeight}|${s.color}`;
      const t = tally.get(k) || { n: 0, el };
      t.n += n; tally.set(k, t);
    }
    let best = null;
    for (const t of tally.values()) if (!best || t.n > best.n) best = t;
    return best ? best.el : null;
  };
  // The descendant that carries most of an element's own text (headings often wrap spans)
  const carrier = (el) => {
    if (!el) return null;
    let best = el, bestN = -1;
    for (const n of [el, ...el.querySelectorAll('*')]) {
      let own = 0;
      for (const c of n.childNodes) if (c.nodeType === 3) own += c.textContent.trim().length;
      if (own > bestN) { best = n; bestN = own; }
    }
    return best;
  };
  // Every text color inside a heading, by characters, with blend modes (split-color headlines)
  const textColors = (el) => {
    if (!el) return undefined;
    const t = {};
    for (const n of [el, ...el.querySelectorAll('*')]) {
      let own = 0;
      for (const c of n.childNodes) if (c.nodeType === 3) own += c.textContent.trim().length;
      if (!own) continue;
      const s = getComputedStyle(n);
      const k = (norm(s.color)?.hex || '?') + (s.mixBlendMode !== 'normal' ? ` (${s.mixBlendMode})` : '');
      t[k] = (t[k] || 0) + own;
    }
    return Object.keys(t).length > 1 ? t : undefined;
  };
  const firstVisible = (sel) => {
    for (const el of document.querySelectorAll(sel)) {
      const r = el.getBoundingClientRect();
      if (visible(el, r) && (el.innerText || '').trim()) return el;
    }
    return null;
  };

  // ---- key elements as rendered
  const key = {
    body: pick(document.body),
    h1: pick(carrier(firstVisible('h1'))), h2: pick(carrier(firstVisible('h2'))), h3: pick(carrier(firstVisible('h3'))),
    p: pick(modeStyle('p') || firstVisible('main p, p')), heroSubtitle: pick(firstVisible('main p, p')), link: pick(firstVisible('main p a, article a, p a')),
    navLink: pick(firstVisible('header nav a, nav a, header a')),
    footer: pick(document.querySelector('footer')),
    code: pick(firstVisible('code, pre')),
  };
  Object.keys(key).forEach(k => key[k] == null && delete key[k]);
  for (const h of ['h1', 'h2']) if (key[h]) key[h].textColors = textColors(firstVisible(h));

  // ---- buttons / CTAs
  const buttons = [];
  const seenBtn = new Set();
  for (const el of document.querySelectorAll('button, [role=button], a[class*=btn], a[class*=button], a[class*=cta], a[class*=Button], input[type=submit]')) {
    const r = el.getBoundingClientRect();
    const t = (el.innerText || el.value || '').trim().replace(/\s+/g, ' ');
    if (!visible(el, r) || !t || t.length > 40 || r.top > LIMIT_Y || r.height > 80) continue;
    const p = pick(el);
    const parentBg = el.parentElement ? effBg(el.parentElement) : p.bg;
    if (p.bg === parentBg && !p.border && !p.shadow) continue;  // plain text links and menu toggles
    const sig = `${p.bg}|${p.color}|${p.radius}|${p.border}`;
    if (seenBtn.has(sig)) continue;
    seenBtn.add(sig);
    buttons.push({ text: t, ...p, h: Math.round(r.height), w: Math.round(r.width) });
    if (buttons.length >= 8) break;
  }

  // ---- area-weighted backgrounds, text colors and fonts by amount of text
  const bgArea = {}, textColor = {}, fontByText = {};
  let mediaArea = 0;
  const opaque = new Map();
  const clipArea = (r) => {
    const w = Math.max(0, Math.min(r.right, vw) - Math.max(r.left, 0));
    const top = r.top + window.scrollY, bot = r.bottom + window.scrollY;
    const h = Math.max(0, Math.min(bot, LIMIT_Y) - Math.max(top, 0));
    return w * h;
  };
  const rootBg = effBg(document.body);
  bgArea[rootBg] = vw * LIMIT_Y;
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const s = getComputedStyle(el);
    if (s.display === 'none' || s.visibility === 'hidden' || inOverlay(el)) continue;
    const tag = el.tagName;
    if (tag === 'IMG' || tag === 'VIDEO' || tag === 'PICTURE' || tag === 'CANVAS') mediaArea += clipArea(r);
    const c = norm(s.backgroundColor);
    if (c && c.a > 0.5) {
      const area = clipArea(r);
      if (area > 0) {
        bgArea[c.hex] = (bgArea[c.hex] || 0) + area;
        // subtract from the nearest opaque ancestor (or the page) so nesting is not double counted
        let anc = el.parentElement, under = rootBg;
        while (anc && !opaque.has(anc)) anc = anc.parentElement;
        if (anc) under = opaque.get(anc);
        bgArea[under] = (bgArea[under] || 0) - area;
        opaque.set(el, c.hex);
      }
    }
    let own = 0;
    for (const n of el.childNodes) if (n.nodeType === 3) own += n.textContent.trim().length;
    if (own > 0 && s.visibility !== 'hidden') {
      const tc = norm(s.color);
      if (tc) textColor[tc.hex] = (textColor[tc.hex] || 0) + own;
      const fam = s.fontFamily.split(',')[0].replace(/["']/g, '').trim();
      fontByText[fam] = (fontByText[fam] || 0) + own;
    }
  }
  const share = (o, n) => {
    const tot = Object.values(o).reduce((a, b) => a + Math.max(0, b), 0) || 1;
    return Object.fromEntries(Object.entries(o).filter(([, v]) => v > 0)
      .sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => [k, Math.round((v / tot) * 1000) / 10]));
  };

  // ---- centered containers (layout width)
  const containers = {};
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (r.width < 480 || r.width > vw - 24 || r.height < 80 || inOverlay(el)) continue;
    if (Math.abs(r.left - (vw - r.right)) > 3) continue;
    const w = Math.round(r.width);
    containers[w] = (containers[w] || 0) + 1;
  }
  const topContainers = Object.fromEntries(Object.entries(containers).sort((a, b) => b[1] - a[1]).slice(0, 6));

  // ---- header behavior
  const hdr = document.querySelector('header') || document.querySelector('nav');
  let stickyHeader = null;
  if (hdr) {
    let pos = 'static';
    for (let n = hdr; n && n !== document.body; n = n.parentElement) {
      const ps = getComputedStyle(n).position;
      if (ps === 'sticky' || ps === 'fixed') { pos = ps; break; }
    }
    stickyHeader = { position: pos, height: Math.round(hdr.getBoundingClientRect().height), bg: effBg(hdr) };
  }

  // ---- rendered outline: big blocks in document order
  const outline = [];
  const root = document.querySelector('main') || document.body;
  const blocks = Array.from(root.children).length > 2 ? Array.from(root.children) : Array.from(root.querySelectorAll(':scope > * > *'));
  const all = [document.querySelector('header'), ...blocks, document.querySelector('footer')].filter(Boolean);
  const seen = new Set();
  for (const el of all) {
    if (seen.has(el)) continue; seen.add(el);
    const r = el.getBoundingClientRect();
    if (r.height < 60 || !visible(el, r)) continue;
    const hd = el.querySelector('h1, h2, h3');
    let cols = '';
    const grid = el.querySelector('[style*=grid], [class*=grid], [class*=cols], [class*=columns]') || el;
    const gs = getComputedStyle(grid);
    if (gs.display.includes('grid') && gs.gridTemplateColumns !== 'none') cols = `grid ${gs.gridTemplateColumns.split(' ').length} cols`;
    else {
      const kids = Array.from(el.querySelectorAll('*')).find(k => getComputedStyle(k).display.includes('flex') && k.children.length >= 3);
      if (kids) cols = `flex row of ${kids.children.length}`;
    }
    outline.push({
      tag: el.tagName.toLowerCase(), heading: hd ? hd.innerText.trim().replace(/\s+/g, ' ').slice(0, 80) : '',
      h: Math.round(r.height), bg: effBg(el), layout: cols,
      media: el.querySelectorAll('img, video, picture, svg').length,
      pad: getComputedStyle(el).paddingTop,
    });
    if (outline.length >= 24) break;
  }

  // ---- stylesheets we can read: root variables, breakpoints, font faces
  const rootVars = {}, media = [], fontFaces = [], unreadableSheets = [];
  const walk = (rules) => {
    for (const r of rules) {
      if (r.type === 4) { media.push(r.conditionText || r.media.mediaText); walk(r.cssRules); }
      else if (r.cssRules && r.type !== 7) { walk(r.cssRules); }
      if (r.type === 5) {
        fontFaces.push({ 'font-family': r.style.getPropertyValue('font-family'), 'font-weight': r.style.getPropertyValue('font-weight') || '400',
          'font-style': r.style.getPropertyValue('font-style') || 'normal', src: r.style.getPropertyValue('src').slice(0, 200) });
      }
      if (r.type === 1 && /^(:root|html|body|:host)(\s*,|$)/.test(r.selectorText || '')) {
        for (const p of r.style) if (p.startsWith('--') && Object.keys(rootVars).length < 400)
          rootVars[p] = rootVars[p] || r.style.getPropertyValue(p).trim().slice(0, 120);
      }
    }
  };
  for (const sh of document.styleSheets) {
    try { walk(sh.cssRules); } catch (e) { unreadableSheets.push(sh.href); }
  }
  // Cross-origin sheets: download the text again and read it with patterns
  let fetched = 0;
  for (const href of unreadableSheets.filter(Boolean).slice(0, 10)) {
    try {
      const res = await fetch(href, { credentials: 'omit' });
      if (!res.ok) continue;
      const css = (await res.text()).slice(0, 3000000).replace(/\/\*[\s\S]*?\*\//g, '');
      fetched++;
      for (const m of css.matchAll(/@media([^{]+)\{/g)) media.push(m[1].trim());
      for (const m of css.matchAll(/(?:^|})\s*((?::root|html|body|:host)[^{}]*)\{([^{}]*)\}/g)) {
        if (!/^(:root|html|body|:host)(\s*,|\s*$)/.test(m[1].trim())) continue;
        for (const d of m[2].matchAll(/(--[\w-]+)\s*:\s*([^;]+)/g))
          if (Object.keys(rootVars).length < 400 && !(d[1] in rootVars)) rootVars[d[1]] = d[2].trim().slice(0, 120);
      }
      for (const m of css.matchAll(/@font-face\s*\{([^}]*)\}/g)) {
        const g = (p) => (m[1].match(new RegExp(p + '\\s*:\\s*([^;]+)')) || [])[1] || '';
        if (fontFaces.length < 40) fontFaces.push({ 'font-family': g('font-family'), 'font-weight': g('font-weight') || '400',
          'font-style': g('font-style') || 'normal', src: g('src').slice(0, 200) });
      }
    } catch (e) { /* CORS refused: leave it in unreadableSheets */ }
  }
  // Chrome lists every custom property in computed style, even from sheets scripts cannot read.
  // Keep the ones most likely to be design tokens, ranked, so the output stays small.
  const htmlCs = getComputedStyle(document.documentElement);
  const allVars = Array.from(htmlCs).filter(p => p.startsWith('--'));
  const val = (p) => htmlCs.getPropertyValue(p).trim();
  const rank = [
    [/brand|primary|accent|secondary|highlight|cta/i, 45],
    [/font|family|typeface|text-size|type|heading|leading|tracking|weight|line-?height/i, 40],
    [/space|spacing|gap|gutter|container|max-w|width|breakpoint|screen/i, 30],
    [/radius|rounded|shadow|elevation|duration|ease|transition/i, 25],
    [/color|colour|bg|background|surface|ink|text|border|fg|neutral|gray|grey/i, 80],
  ];
  const kept = {};
  for (const [rx, cap] of rank) {
    let n = 0;
    for (const p of allVars) {
      if (n >= cap || Object.keys(kept).length >= 220) break;
      if (p in kept || !rx.test(p)) continue;
      const v = val(p);
      if (!v || v.length > 70) continue;
      kept[p] = v; n++;
    }
  }
  for (const [k, v] of Object.entries(rootVars)) if (Object.keys(kept).length < 240 && !(k in kept)) kept[k] = (val(k) || v).slice(0, 70);
  const rootVarsTotal = allVars.length;

  // ---- copy for voice analysis (same keys as the Python HTML parser)
  const txt = (el) => (el.innerText || '').trim().replace(/\s+/g, ' ');
  const uniq = (xs, n, max = 300) => [...new Set(xs.filter(Boolean).map(x => x.slice(0, max)))].slice(0, n);
  const vis = (sel) => Array.from(document.querySelectorAll(sel)).filter(e => visible(e, e.getBoundingClientRect()));
  const meta = (n) => document.querySelector(`meta[name="${n}"], meta[property="${n}"]`)?.content || '';
  const text = {
    title: document.title, description: meta('description'), og_title: meta('og:title'), og_description: meta('og:description'),
    h1: uniq(vis('h1').map(txt), 5), h2: uniq(vis('h2').map(txt), 25, 160), h3: uniq(vis('h3').map(txt), 20, 140),
    nav: uniq(vis('header a, nav a').map(txt).filter(t => t.length < 40), 30),
    ctas: uniq(buttons.map(b => b.text).concat(vis('button, a[class*=btn], a[class*=button], a[class*=cta]').map(txt).filter(t => t.length < 50)), 25),
    paragraphs: uniq(vis('main p, section p, article p, blockquote, li').filter(e => !e.closest('footer, nav'))
      .map(txt).filter(t => t.split(' ').length >= 6), 25, 260),
    footer: uniq(vis('footer p, footer a, footer li').map(txt).filter(t => t.length < 120), 15, 120),
  };

  return JSON.stringify({
    kind: 'browser_capture', url: location.href, viewport: `${vw}x${vh}`, pageHeight: Math.round(docH),
    overlaysSkipped: [...new Set([...ovCache.entries()].filter(([n, v]) => v && (n.getAttribute('role') === 'dialog' ||
      getComputedStyle(n).position === 'fixed')).map(([n]) => (n.id || (typeof n.className === 'string' ? n.className : '') || n.tagName).toString().slice(0, 40)))].slice(0, 6),
    meta: { title: document.title, description: meta('description'), theme_color: meta('theme-color'),
      lang: document.documentElement.lang },
    key, buttons,
    fontsLoaded: [...new Set(Array.from(document.fonts || []).filter(f => f.status === 'loaded')
      .map(f => `${f.family.replace(/["']/g, '')} ${f.weight} ${f.style}`))].slice(0, 30),
    fontByText: share(fontByText, 6), bgArea: share(bgArea, 8), textColor: share(textColor, 8),
    mediaArea: Math.min(100, Math.round((mediaArea / (vw * LIMIT_Y)) * 1000) / 10),
    containers: topContainers, stickyHeader, outline,
    rootVars: kept, rootVarsTotal, media: [...new Set(media)].slice(0, 60), fontFaces: fontFaces.slice(0, 40),
    unreadableSheets: unreadableSheets.filter(Boolean).slice(0, 10), refetchedSheets: fetched, text,
  });
})()
