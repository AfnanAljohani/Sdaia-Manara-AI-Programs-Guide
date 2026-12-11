// Builds app/www: the published site's pages, bundled so the app works offline.
// Changes from the website copy: fonts are bundled (no Google Fonts request), and native.js is added.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const app = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const site = path.join(app, '..', 'frontend');
const www = path.join(app, 'www');
fs.rmSync(www, { recursive: true, force: true });
fs.mkdirSync(www, { recursive: true });

const pages = ['index.html', 'platform/index.html', 'trust/index.html', 'about/index.html', 'privacy/index.html', 'slides/index.html'];
const assets = ['assets/site.css', 'assets/site.js', 'assets/catalog-status.json', 'assets/linkedin-qr.svg'];
for (const f of [...pages, ...assets]) {
  const src = path.join(site, f);
  if (!fs.existsSync(src)) continue;
  fs.mkdirSync(path.dirname(path.join(www, f)), { recursive: true });
  fs.copyFileSync(src, path.join(www, f));
}
for (const d of ['slides/assets', 'slides/img']) {
  const src = path.join(site, d);
  if (fs.existsSync(src)) fs.cpSync(src, path.join(www, d), { recursive: true });
}

// bundled fonts: the same families and weights the pages ask Google Fonts for
const fonts = path.join(www, 'fonts'); fs.mkdirSync(path.join(fonts, 'files'), { recursive: true });
const want = { 'ibm-plex-sans-arabic': ['arabic', 'latin'], 'reem-kufi': ['arabic', 'latin'], 'ibm-plex-mono': ['latin'] };
const weights = { 'ibm-plex-sans-arabic': [400, 500, 600, 700], 'reem-kufi': [500, 600, 700], 'ibm-plex-mono': [400, 500] };
let css = '';
for (const [fam, subsets] of Object.entries(want)) {
  const dir = path.join(app, 'node_modules', '@fontsource', fam);
  for (const s of subsets) for (const w of weights[fam]) {
    const f = path.join(dir, `${s}-${w}.css`);
    if (!fs.existsSync(f)) continue;
    css += fs.readFileSync(f, 'utf8').replace(/,\s*url\([^)]*\.woff\) format\('woff'\)/g, '').replace(/url\(\.\/files\//g, 'url(files/') + '\n';
  }
  for (const file of fs.readdirSync(path.join(dir, 'files'))) if (file.endsWith('.woff2')) fs.copyFileSync(path.join(dir, 'files', file), path.join(fonts, 'files', file));
  fs.copyFileSync(path.join(dir, 'LICENSE'), path.join(fonts, `LICENSE-${fam}.txt`));
}
fs.writeFileSync(path.join(fonts, 'fonts.css'), css);
fs.copyFileSync(path.join(app, 'web-extra', 'native.js'), path.join(www, 'native.js'));

// the app draws under the status bar and the home indicator (viewport-fit=cover), so the fixed bars keep clear of them
const APP_CSS = 'header.top{padding-top:env(safe-area-inset-top)}.chat.full,.dock.full{padding-top:env(safe-area-inset-top)}';
for (const f of pages) {
  const p = path.join(www, f);
  if (!fs.existsSync(p)) continue;
  const depth = f.split('/').length - 1, up = '../'.repeat(depth);
  let h = fs.readFileSync(p, 'utf8');
  h = h.replace(/<link rel="preconnect" href="https:\/\/fonts\.(googleapis|gstatic)\.com"[^>]*>\s*/g, '');
  h = h.replace(/<link href="https:\/\/fonts\.googleapis\.com\/css2\?[^"]*" rel="stylesheet">/, `<link href="${up}fonts/fonts.css" rel="stylesheet">`);
  h = h.replace(/style-src 'self' 'unsafe-inline' https:\/\/fonts\.googleapis\.com/, "style-src 'self' 'unsafe-inline'").replace(/font-src https:\/\/fonts\.gstatic\.com/, "font-src 'self'");
  h = h.replace('</title>', `</title>\n<script src="${up}native.js"></script>\n<style>${APP_CSS}</style>`);
  fs.writeFileSync(p, h);
}
console.log('www ready:', fs.readdirSync(www).join(', '));
