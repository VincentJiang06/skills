import fs from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { chromium } from 'playwright-core';

const [directory, entry, outputParent, button, expectedText] = process.argv.slice(2);
if (!directory || !entry || !outputParent || process.argv.length > 7) {
  throw new Error('Usage: node check.mjs STATIC_DIRECTORY ENTRY_HTML OUTPUT_PARENT [BUTTON_NAME [EXPECTED_VISIBLE_TEXT]]');
}
process.umask(0o077);
const root = await fs.realpath(directory);
if (!(await fs.stat(root)).isDirectory() || (await fs.lstat(directory)).isSymbolicLink() ||
    root === path.parse(root).root || root === await fs.realpath(process.env.HOME || '/')) {
  throw new Error('Select a dedicated static build directory, not a home or filesystem root');
}
const origin = 'http://localhost';
const output = await fs.mkdtemp(path.join(await fs.realpath(outputParent), 'ui-check-'));
const types = new Map(Object.entries({
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.mjs': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.gif': 'image/gif', '.ico': 'image/x-icon', '.woff': 'font/woff', '.woff2': 'font/woff2',
  '.ttf': 'font/ttf', '.avif': 'image/avif', '.wasm': 'application/wasm'
}));
const policy = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; object-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'; worker-src 'none'";
function contained(relative) {
  return relative !== '' && relative !== '..' && !relative.startsWith('..' + path.sep) && !path.isAbsolute(relative) && !relative.split(path.sep).some(s => s.startsWith('.'));
}
async function fileData(relative) {
  if (!contained(relative)) throw new Error('Path outside static directory');
  let candidate = root;
  for (const part of relative.split(path.sep)) {
    candidate = path.join(candidate, part);
    if ((await fs.lstat(candidate)).isSymbolicLink()) throw new Error('Linked asset path is unsupported');
  }
  const resolved = await fs.realpath(candidate);
  if (!contained(path.relative(root, resolved))) throw new Error('Asset outside static directory');
  const contentType = types.get(path.extname(resolved).toLowerCase());
  const stat = await fs.stat(resolved);
  if (!contentType || !stat.isFile() || stat.size > 32 * 1024 * 1024) throw new Error('Unsupported static asset');
  return { contentType, body: await fs.readFile(resolved) };
}
if (path.extname(entry).toLowerCase() !== '.html') throw new Error('Expected .html entry');
await fileData(entry);
const browserEnv = Object.fromEntries(['HOME','TMPDIR','PATH','LANG','LC_ALL'].filter(k => process.env[k]).map(k => [k, process.env[k]]));
const browser = await chromium.launch({channel: 'chrome', headless: true, chromiumSandbox: true,
  env: browserEnv, args: ['--disable-background-networking','--disable-extensions','--disable-sync',
    '--host-resolver-rules=MAP * ~NOTFOUND','--force-webrtc-ip-handling-policy=disable_non_proxied_udp',
    '--proxy-server=http://127.0.0.1:9','--proxy-bypass-list=<-loopback>']});
try {
  for (const [name, width, height] of [['desktop',1280,800],['mobile',390,844]]) {
    const context = await browser.newContext({viewport:{width,height}, isMobile:name==='mobile',
      hasTouch:name==='mobile', serviceWorkers:'block', acceptDownloads:false, offline:true});
    try {
      let blocked = 0, errors = 0, missing = 0;
      await context.routeWebSocket('**/*', socket => socket.close());
      await context.route('**/*', async route => {
        const req = route.request();
        const url = new URL(req.url());
        if (url.origin !== origin || req.method() !== 'GET') { blocked++; return route.abort(); }
        try {
          const asset = await fileData(decodeURIComponent(url.pathname.slice(1)));
          await route.fulfill({...asset, headers:{'content-security-policy':policy,'x-content-type-options':'nosniff'}});
        } catch { missing++; await route.fulfill({status:404, body:'Missing static asset'}); }
      });
      const page = await context.newPage();
      page.setDefaultTimeout(5000);
      page.on('pageerror', () => errors++);
      const url = new URL(entry.split('/').map(encodeURIComponent).join('/'), origin);
      await page.goto(url.href, {waitUntil:'load'});
      await page.waitForFunction(() => !document.fonts || document.fonts.status === 'loaded', undefined, { timeout: 8000 });
      await page.keyboard.press('Tab');
      const keyboardFocus = await page.evaluate(() => document.activeElement !== document.body && document.activeElement !== null);
      if (button) await page.getByRole('button',{name:button,exact:true}).click();
      if (expectedText) await page.getByText(expectedText,{exact:true}).waitFor({state:'visible'});
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
      const screenshot = path.join(output,name+'.png');
      await page.screenshot({path:screenshot, animations:'disabled'});
      console.log(JSON.stringify({name,width,height,keyboardFocus,overflow,errors,missing,blocked,screenshot}));
      if (errors || overflow || missing) process.exitCode = 1;
    } finally { await context.close(); }
  }
} finally { await browser.close(); }
