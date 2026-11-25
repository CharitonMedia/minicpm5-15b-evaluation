const { chromium } = require('/driver/package');
const fs = require('node:fs');
const app = 'https://odyssey.invalid/project-odyssey.html';
(async () => {
  const browser = await chromium.launch({
    executablePath: '/browser/chrome-headless-shell',
    args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });
  try {
    const page = await browser.newPage({viewport:{width:1440,height:900}, serviceWorkers:'block'});
    const events = [];
    const captures = [];
    const seen = new Set();
    const artifacts = fs.existsSync('/input/assets.json') ? JSON.parse(fs.readFileSync('/input/assets.json', 'utf8')) : {};
    page.on('pageerror', error => events.push({event:'pageerror', message:error.message}));
    page.on('console', message => {
      if (message.type() === 'error' || message.type() === 'warning') {
        events.push({event:'console', type:message.type(), message:message.text().slice(0,500)});
      }
    });
    await page.route('**/*', async route => {
      const url = route.request().url();
      if (url === app) {
        return route.fulfill({status:200, path:'/input/project-odyssey.html', contentType:'text/html; charset=utf-8'});
      }
      if (Object.hasOwn(artifacts,url)) {
        return route.fulfill({status:200, path:'/input/'+artifacts[url], contentType:'application/javascript',
                              headers:{'access-control-allow-origin':'*'}});
      }
      if (!seen.has(url)) events.push({event:'blocked-resource',url});
      seen.add(url);
      return route.abort();
    });
    await page.goto(app,{waitUntil:'domcontentloaded',timeout:12000});
    await page.waitForTimeout(1000);
    captures.push(await page.evaluate(() => ({
      title:document.title,
      body:document.body.innerText.slice(0,4000),
      canvases:[...document.querySelectorAll('canvas')].map(c=>({width:c.width,height:c.height})),
      controls:[...document.querySelectorAll('button,input[type=range],select,[role=button]')].map(e=>({
        id:e.id, title:e.title, text:e.innerText, type:e.type, disabled:e.disabled
      }))
    })));
    await page.screenshot({path:'/output/initial.png',timeout:10000});
    fs.writeFileSync('/output/browser.json',JSON.stringify({captures,events},null,2)+'\n');
    console.log(JSON.stringify({captures,events}));
  } finally {
    await browser.close();
  }
})().catch(error=>{console.error(error.message);process.exitCode=1;});
