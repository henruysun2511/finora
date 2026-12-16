const fs = require('fs');
const path = require('path');
const dir = __dirname;
const screens = path.join(dir, 'screens');
const order = ['auth','home','chat','locket','calendar','stats','budget','accounts','settings','lock','notif','addtx'];

function captureWraps(html) {
  const out = [];
  const re = /<div class="frame-wrap">/g;
  let m;
  while ((m = re.exec(html))) {
    let depth = 0;
    const scan = /<div\b|<\/div>/g;
    scan.lastIndex = m.index;
    let tag;
    while ((tag = scan.exec(html))) {
      if (tag[0] === '<div') depth++;
      else {
        depth--;
        if (depth === 0) { out.push(html.slice(m.index, tag.index + 6)); break; }
      }
    }
    if (depth !== 0) { console.error('balance fail'); process.exit(1); }
  }
  return out;
}

let sections = '';
sections += '    ' + `<div class="screen-sec on" id="sec-auth">` + '\n';
sections += '      <div class="frame-grid">\n';
sections += captureWraps(fs.readFileSync(path.join(screens, 'auth.html'), 'utf8'))
  .map(w => w.split('\n').map(l => '        ' + l).join('\n')).join('\n') + '\n';
sections += '      </div>\n    </div>\n\n';

for (let i = 1; i < order.length; i++) {
  const s = order[i];
  const wraps = captureWraps(fs.readFileSync(path.join(screens, s + '.html'), 'utf8'));
  sections += '    ' + '<div class="screen-sec" id="sec-' + s + '">' + '\n';
  sections += '      <div class="frame-grid">\n';
  sections += wraps.map(w => w.split('\n').map(l => '        ' + l).join('\n')).join('\n') + '\n';
  sections += '      </div>\n    </div>\n\n';
}

let index = fs.readFileSync(path.join(dir, 'index.html'), 'utf8');
const mainBody =
`    <h1 class="sol-title">Rolly Mobile</h1>
    <p class="sol-sub">Bộ giao diện theo phong cách SOLARN — Inter · Primary blue · Radius lớn · Lucide icons</p>

${sections}`;
index = index.replace(/<main class="sol-main">[\s\S]*?<\/main>/, '<main class="sol-main">\n' + mainBody + '  </main>');
fs.writeFileSync(path.join(dir, 'index.html'), index, 'utf8');
console.log('index.html rebuilt (inline sections, no iframes): ' + order.length + ' sections');