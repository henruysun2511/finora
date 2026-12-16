const fs = require('fs');
const dir = 'F:/mobile/flutter/ui/ui-sample-3/icons';
const files = fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort();
let symbols = files.map(f => {
  const name = f.replace('.svg', '');
  let c = fs.readFileSync(dir + '/' + f, 'utf8');
  const m = c.match(/<svg[^>]*viewBox="([^"]+)"[^>]*>([\s\S]*?)<\/svg>/);
  if (!m) return '';
  return '<symbol id="icon-' + name + '" viewBox="' + m[1] + '">' + m[2].trim() + '</symbol>';
}).join('');
const sprite = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">' + symbols + '</svg>';
const js = 'document.write(' + JSON.stringify(sprite) + ');';
fs.writeFileSync('F:/mobile/flutter/ui/ui-sample-3/icons.js', js);
console.log('icons.js written, symbols: ' + files.length + ', size: ' + js.length);
