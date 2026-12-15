// extrai textos em inglês visíveis na interface (JSX, atributos, propriedades de exibição, toasts)
const ts = require(process.env.TYPESCRIPT || 'typescript');
const fs = require('fs'), path = require('path');
const raiz = process.argv[2], saida = process.argv[3];
const ATTRS = new Set(['placeholder','label','title','tooltip','description','text','aria-label','alt','data-tooltip-content','hint','confirmText','cancelText','message','subtitle','buttonText','emptyText','helperText','approveButton','cancelButton','info','tooltipText','heading','header','emptyMessage']);
const PROPS = new Set(['label','placeholder','title','description','text','hint','message','tooltip','subtitle','approveButton','cancelButton','buttonText','emptyText','helperText','heading','info','error','success','warning']);
const CALLS = new Set(['show','deleteDialog','areYouSure','alert','confirm','setError','fireEvent','toast']);
const ingles = (s) => /[A-Za-z]{2,}/.test(s) && !/^(https?:|\/|#|\.|@|[a-z0-9_\-\.\/]+$)/.test(s.trim()) && /[a-z]/.test(s) && !/^[A-Z][a-zA-Z0-9]*[A-Z][a-zA-Z0-9]*$/.test(s.trim());
const res = [];
function walk(dir) { for (const f of fs.readdirSync(dir)) { const p = path.join(dir, f); if (f === 'node_modules' || f === 'locales') continue; const st = fs.statSync(p); if (st.isDirectory()) walk(p); else if (/\.tsx?$/.test(f) && !/\.d\.ts$/.test(f) && !/\.(spec|test)\./.test(f)) arquivo(p); } }
function arquivo(p) {
  const src = fs.readFileSync(p, 'utf8');
  const sf = ts.createSourceFile(p, src, ts.ScriptTarget.Latest, true, p.endsWith('x') ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
  const add = (node, tipo, texto) => {
    const ini = node.getStart(sf), fim = node.getEnd();
    // trecho de contexto: o nó pai que identifica o uso (atributo, propriedade, chamada)
    let ci = ini - 1, cf = fim + 1; const pai = node.parent;
    if (tipo === 'str' && pai) {
      if (ts.isJsxAttribute(pai) || ts.isPropertyAssignment(pai)) { ci = pai.getStart(sf); cf = pai.getEnd(); }
      else if (ts.isJsxExpression(pai)) { ci = pai.getStart(sf); cf = pai.getEnd();
        if (pai.parent && ts.isJsxAttribute(pai.parent)) ci = pai.parent.getStart(sf); }
      else if (ts.isCallExpression(pai)) { ci = pai.expression.getStart(sf); cf = pai.getEnd(); }
      else if (ts.isConditionalExpression(pai)) { ci = ini - 2; cf = fim; }
    }
    res.push({ arq: path.relative(raiz, p), tipo, texto, bruto: src.slice(ini, fim), de: src.slice(ci, cf), linha: sf.getLineAndCharacterOfPosition(ini).line + 1 });
  };
  const visit = (n) => {
    if (n.kind === ts.SyntaxKind.JsxText) {
      const t = n.getText(sf).trim();
      if (t && /[A-Za-z]{2,}/.test(t) && /[a-z]/.test(t)) add(n, 'jsx', t);
    } else if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) {
      const t = n.text; const pai = n.parent;
      let ok = false;
      if (pai && ts.isJsxAttribute(pai) && ATTRS.has(pai.name.getText(sf))) ok = true;
      else if (pai && ts.isJsxExpression(pai) && pai.parent && ts.isJsxAttribute(pai.parent) && ATTRS.has(pai.parent.name.getText(sf))) ok = true;
      else if (pai && ts.isJsxExpression(pai) && pai.parent && (ts.isJsxElement(pai.parent) || ts.isJsxFragment(pai.parent))) ok = true;
      else if (pai && ts.isPropertyAssignment(pai) && pai.initializer === n && PROPS.has(pai.name.getText(sf).replace(/['"]/g, ''))) ok = true;
      else if (pai && ts.isCallExpression(pai) && pai.arguments[0] === n) {
        const e = pai.expression; const nome = ts.isPropertyAccessExpression(e) ? e.name.getText(sf) : e.getText(sf);
        if (CALLS.has(nome)) ok = true;
      } else if (pai && ts.isCallExpression(pai) && pai.arguments.includes(n)) {
        const e = pai.expression; const nome = ts.isPropertyAccessExpression(e) ? e.name.getText(sf) : e.getText(sf);
        if (nome === 'deleteDialog' || nome === 'areYouSure') ok = true;
      } else if (pai && ts.isConditionalExpression(pai) && (pai.whenTrue === n || pai.whenFalse === n)) {
        // ternário dentro de JSX ou atributo de exibição
        let a = pai.parent; while (a && ts.isParenthesizedExpression(a)) a = a.parent;
        if (a && ts.isJsxExpression(a)) ok = true;
      }
      if (ok && ingles(t)) add(n, 'str', t);
    }
    ts.forEachChild(n, visit);
  };
  visit(sf);
}
for (const d of process.argv.slice(4)) walk(path.join(raiz, d));
fs.writeFileSync(saida, JSON.stringify(res, null, 1));
console.log(res.length, 'ocorrências', new Set(res.map(r => r.texto)).size, 'textos únicos');
