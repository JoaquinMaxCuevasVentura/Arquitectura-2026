// node extraer.js pagina.html salida.json
// Mide la maqueta HTML ya compuesta y la describe en milímetros: imágenes, trazos y párrafos con su estilo.
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const [, , html, salida] = process.argv, b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1361, height: 889 } });
  await p.goto('file://' + path.resolve(html)); await p.evaluate(() => document.fonts.ready);
  const datos = await p.evaluate(() => {
    const MM = document.querySelector('.pliego').getBoundingClientRect().width / 360, PT = 4 / 3;
    const cs = e => getComputedStyle(e), bloque = e => /^(block|grid|list-item)$/.test(cs(e).display);
    const hoja = e => cs(e).display === 'grid' || ![...e.children].some(c => bloque(c) && cs(c).position !== 'absolute');
    const fam = s => s.fontFamily.split(',')[0].replace(/["']/g, '');
    const transparente = c => /rgba\(.*, 0\)|transparent/.test(c);

    // caja sin girar + matriz
    function caja(e, S) {
      const s = cs(e), m = s.transform === 'none' ? null : new DOMMatrix(s.transform);
      let x, y, w = e.offsetWidth, h = e.offsetHeight;
      const previo = e.style.transform; e.style.transform = 'none';
      const r = e.getBoundingClientRect(); x = r.left - S.left; y = r.top - S.top; w = r.width; h = r.height;
      e.style.transform = previo;
      const o = s.transformOrigin.split(' ').map(parseFloat);
      return { x: x / MM, y: y / MM, w: w / MM, h: h / MM, z: +s.zIndex || 0, matriz: m && [m.a, m.b, m.c, m.d], origen: [o[0] / MM, o[1] / MM] };
    }
    function linea(e, fin) {           // línea base del primer o del último renglón
      const t = document.createElement('span'); t.style.cssText = 'display:inline-block;width:0;height:0;text-indent:0;margin:0;padding:0';
      fin ? e.append(t) : e.prepend(t); const r = t.getBoundingClientRect(); t.remove(); return [r.left, r.bottom];
    }
    function corridas(e) {
      const out = [];
      (function anda(n) {
        for (const c of n.childNodes) {
          if (c.nodeType === 3) {
            const s = cs(c.parentElement), a = c.parentElement.closest('a');
            out.push({ guion: c.textContent.includes('\u00ad'), t: c.textContent.replace(/\u00ad/g, '').replace(/[ \t\r\n]+/g, ' '), fam: fam(s), peso: +s.fontWeight, cursiva: s.fontStyle === 'italic', pt: parseFloat(s.fontSize) / PT,
              color: s.color, tr: parseFloat(s.letterSpacing) || 0, may: s.textTransform === 'uppercase', url: a && a.href, abs: s.position === 'absolute' && c.parentElement !== e });
          } else if (c.nodeName === 'BR') out.push({ t: '\u2028', salto: true });
          else if (c.nodeType === 1) { const antes = out.length; anda(c); if (c.parentElement === e && cs(e).display === 'grid') { if (out.length > antes) out[antes].celda = [...e.children].indexOf(c); else out.push({ t: '', celda: [...e.children].indexOf(c) }); } }
        }
      })(e);
      return out;
    }
    function parrafo(e, S) {
      const s = cs(e), i = linea(e, false), f = linea(e, true), r = e.getBoundingClientRect(), clases = []; let q = e;
      while (q && !q.classList.contains('pliego')) { clases.push((q.className || q.tagName.toLowerCase()) + ''); q = q.parentElement; }
      const o = { clases, etiqueta: e.tagName.toLowerCase(), x: (r.left - S.left) / MM, w: r.width / MM, y: (r.top - S.top) / MM, fin: (r.bottom - S.top) / MM, base1: (i[1] - S.top) / MM, baseN: (f[1] - S.top) / MM, x1: (i[0] - S.left) / MM, xN: (f[0] - S.left) / MM,
        interlinea: parseFloat(s.lineHeight) / PT, alinea: s.textAlign, sangria: parseFloat(s.textIndent) / MM || 0, izq: parseFloat(s.paddingLeft) / MM || 0, bajo: parseFloat(s.borderBottomWidth) ? { g: parseFloat(s.borderBottomWidth) / PT, c: s.borderBottomColor, d: (r.bottom - f[1]) / MM } : null,
        sobre: parseFloat(s.borderTopWidth) ? { g: parseFloat(s.borderTopWidth) / PT, c: s.borderTopColor, d: (i[1] - r.top) / MM } : null, unido: s.breakInside === 'avoid', corridas: corridas(e) };
      if (s.display === 'grid') o.rejilla = [...e.children].map(c => { const u = c.getBoundingClientRect(); return { x: (u.left - r.left) / MM, w: u.width / MM, al: cs(c).textAlign, lineas: cs(c).fontSize && renglones(c) }; });
      return o;
    }
    function renglones(c) {            // texto de cada renglón, para partir igual las celdas largas
      const t = c.firstChild; if (!t || t.nodeType !== 3) return null;
      const g = document.createRange(), L = []; let y = null;
      for (let k = 0; k < t.length; k++) { g.setStart(t, k); g.setEnd(t, k + 1); const r = g.getClientRects()[0]; if (!r) continue; if (y === null || r.top > y + 3) { L.push(''); y = r.top; } L[L.length - 1] += t.data[k]; }
      return L.map(x => x.trim().replace(/\u00ad/g, ''));
    }
    // un bloque que mezcla texto suelto y bloques: el texto suelto pasa a ser un párrafo propio
    for (const e of document.querySelectorAll('.pliego div')) if (!hoja(e) && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())) {
      let caja = null;
      for (const n of [...e.childNodes]) if (n.nodeType === 1 && bloque(n)) caja = null; else { if (!caja) { caja = document.createElement('article'); n.before(caja); } caja.append(n); }
    }
    function parrafos(e, S) { return hoja(e) ? (e.textContent.trim() ? [parrafo(e, S)] : []) : [...e.children].flatMap(c => bloque(c) ? parrafos(c, S) : []); }

    return [...document.querySelectorAll('.pliego')].map(P => {
      const S = P.getBoundingClientRect(), items = [];
      for (const e of P.children) {
        const s = cs(e), c = caja(e, S);
        if (e.tagName === 'IMG') { items.push({ tipo: 'img', src: decodeURI(e.getAttribute('src')), ref: e.dataset.ref, ...c }); continue; }
        if (e.tagName === 'svg') { items.push({ tipo: 'trazo', ...c, color: s.stroke, grosor: parseFloat(s.strokeWidth), d: [...e.querySelectorAll('path')].map(q => q.getAttribute('d')) }); continue; }
        const fondo = transparente(s.backgroundColor) ? null : s.backgroundColor, clase = e.className;
        if (!e.textContent.trim() && !fondo && s.backgroundImage === 'none') continue;
        if (!e.textContent.trim()) { items.push({ tipo: 'fondo', clase, fondo, velo: s.backgroundImage !== 'none', ...c }); continue; }
        const sueltos = [...e.querySelectorAll(':scope>.resto,:scope>.fuentes')];
        for (const q of sueltos) items.push({ tipo: 'texto', clase: q.className, ...caja(q, S), z: q.matches('.resto') ? 20 : 5, columnas: 1, hueco: 0, relleno: [parseFloat(cs(q).paddingTop) / MM, 0, 0, 0], parrafos: parrafos(q, S) });
        const ps = [...parrafos(e, S)].filter(q => !/\b(resto|fuentes)\b/.test(q.clases[0]));
        items.push({ tipo: 'texto', clase, fondo, ...c, columnas: +s.columnCount || 1, hueco: (parseFloat(s.columnGap) || 0) / MM, fijo: !!e.style.height, relleno: ['Top', 'Right', 'Bottom', 'Left'].map(l => parseFloat(s['padding' + l]) / MM), parrafos: ps });
      }
      return { id: P.id, negro: P.classList.contains('negro'), items };
    });
  });
  fs.writeFileSync(salida, JSON.stringify(datos)); await b.close();
  console.log(datos.length, 'pliegos,', datos.reduce((n, d) => n + d.items.length, 0), 'objetos');
})();
