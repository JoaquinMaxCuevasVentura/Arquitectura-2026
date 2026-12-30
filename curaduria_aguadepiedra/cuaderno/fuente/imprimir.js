// node imprimir.js salida.pdf [carpeta_para_capturas] [pagina.html]
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [, , pdf, shots, html] = process.argv, b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1361, height: 889 } });
  await p.goto('file://' + path.resolve(html || path.join(__dirname, 'cuaderno.html'))); await p.evaluate(() => document.fonts.ready);
  // avisa de textos que se salen del pliego o se montan entre sí
  const avisos = await p.evaluate(() => {
    const out = [], q = '.ficha,.cuerpo,.verso,.cita,.dato,.poema,.indice,.biblio,.num,.tit';
    for (const s of document.querySelectorAll('.pliego')) {
      const S = s.getBoundingClientRect(), mm = S.width / 360, t = [...s.children].filter(e => e.matches(q)).map(e => [e, e.getBoundingClientRect()]);
      t.forEach(([e, r], i) => {
        if (r.bottom > S.bottom - 3 * mm || r.right > S.right - 3 * mm || e.scrollWidth > e.clientWidth + 2) out.push(`${s.id}: fuera ${e.className} «${e.textContent.slice(0, 30)}» fin ${((r.bottom - S.top) / mm).toFixed(1)}`);
        for (const [f, u] of t.slice(i + 1)) if (r.left < u.right - 1 && u.left < r.right - 1 && r.top < u.bottom - 1 && u.top < r.bottom - 1) out.push(`${s.id}: choque «${e.textContent.slice(0, 24)}» / «${f.textContent.slice(0, 24)}» ${((r.bottom - S.top) / mm).toFixed(1)} > ${((u.top - S.top) / mm).toFixed(1)}`);
      });
    }
    for (const e of document.querySelectorAll('.texto')) if (e.scrollWidth > e.clientWidth + 2 || e.scrollHeight > e.clientHeight + 2) out.push(`${e.parentElement.id}: el texto no cabe`);
    return out;
  });
  console.log(avisos.join('\n') || 'sin choques');
  if (shots) for (const s of await p.$$('.pliego')) await s.screenshot({ path: path.join(shots, (await s.getAttribute('id')) + '.png') });
  if (pdf && pdf !== '-') await p.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
