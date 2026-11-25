const fs = require('node:fs');
const {chromium} = require('/driver/package');
const pageURL = 'https://odyssey.invalid/project-odyssey.html';
const cid = { 'three.module.js': '/input/three.module.js', 'OrbitControls.js': '/input/OrbitControls.js' };

async function run() {
  const browser = await chromium.launch({
    executablePath: '/browser/chrome-headless-shell',
    args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });
  const page = await browser.newPage({viewport:{width:1280,height:800}, serviceWorkers:'block'});
  const checks = {};
  const errors = [];
  const blocked = [];
  try {
    page.on('pageerror', e => errors.push(e.message.slice(0, 500)));
    page.on('console', m => {if (m.type()==='error') errors.push(m.text().slice(0, 500));});
    await page.addInitScript(() => {
      window.__odysseyDraws = 0;
      for (const klass of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) {
        if (!klass) continue;
        for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) {
          const method = klass.prototype[name];
          if (!method) continue;
          klass.prototype[name] = function(...args) {
            window.__odysseyDraws++;
            return method.apply(this,args);
          };
        }
      }
    });
    await page.route('**/*', async route => {
      const req = route.request().url();
      if (req===pageURL) return route.fulfill({path:'/input/project-odyssey.html',contentType:'text/html'});
      const asset = req.match(/^https:\/\/(?:cdn\.jsdelivr\.net\/npm|unpkg\.com)\/three@0\.160\.0\/(?:build\/(three\.module\.js)|examples\/jsm\/controls\/(OrbitControls\.js))$/);
      if (asset) return route.fulfill({path:cid[asset[1]||asset[2]],contentType:'application/javascript',
                                      headers:{'access-control-allow-origin':'*'}});
      if (!blocked.includes(req)) blocked.push(req);
      return route.abort();
    });
    await page.goto(pageURL,{waitUntil:'domcontentloaded',timeout:10000});
    await page.waitForTimeout(500);
    checks.webgl_starts = await page.evaluate(() => Boolean(document.querySelector('canvas')) && window.__odysseyDraws>0);
    await page.screenshot({path:'/output/start.png',timeout:6500});
    if (checks.webgl_starts) {
      const play = page.locator('#play-btn').first();
      const range = page.locator('#timeline-range').first();
      const timer = () => range.evaluate(el=>Number(el.value));
      const label = () => page.locator('#act-label').first().textContent({timeout:1000});
      const draws = () => page.evaluate(()=>window.__odysseyDraws);
      const attempt = async (key, f) => {try {checks[key]=Boolean(await f());}
        catch(e){checks[key]=false; errors.push(key + ': '+e.message.split('\n')[0].slice(0,250));}};
      await attempt('play_starts_mission', async()=>{
        await play.click({timeout:1800});
        const first=await timer();
        await page.waitForTimeout(700);
        return await timer()>first && /\b(?:act\s+)?(?:i|1)\b/i.test(await label());
      });
      await attempt('pause_and_resume', async()=>{
        await play.click({timeout:1400});
        const paused=await timer();
        await page.waitForTimeout(450);
        if (await timer()!==paused) return false;
        await play.click({timeout:1400});
        await page.waitForTimeout(600);
        return await timer()>paused;
      });
      for (const [i,roman] of ['I','II','III','IV'].entries()) {
        await attempt('act_'+(i+1), async()=>{
          const button=page.locator('[data-act="'+(i+1)+'"]:visible').first();
          await button.click({timeout:1600});
          const before=await draws();
          await page.waitForTimeout(400);
          const value=await label();
          const ok=new RegExp('\\b(?:act\\s+)?(?:'+roman+'|'+(i+1)+')\\b','i').test(value) && (await draws())>before;
          if(ok) await page.screenshot({path:'/output/act-'+(i+1)+'.png',timeout:6500});
          return ok;
        });
      }
      await attempt('seek', async()=>{
        const before=await timer();
        const target=await range.evaluate(el=>{
          const v=Number(el.max)*0.65;
          el.value=String(v);
          el.dispatchEvent(new Event('input',{bubbles:true}));
          return Number(el.value);
        });
        await page.waitForTimeout(160);
        return target!==before && (await timer())>=target-2;
      });
      await attempt('restart', async()=>{
        await page.locator('#restart-btn').first().click({timeout:1400});
        return (await timer())<=2 && (await label()).match(/\b(?:act\s+)?(?:i|1)\b/i);
      });
    }
    checks.no_javascript_or_webgl_errors = errors.length===0;
    const expected=['webgl_starts','play_starts_mission','pause_and_resume','act_1','act_2','act_3','act_4','seek','restart','no_javascript_or_webgl_errors'];
    fs.writeFileSync('/output/browser.json', JSON.stringify({
      passed:expected.every(k=>checks[k]===true), checks, not_run:expected.filter(k=>!(k in checks)),
      errors:[...new Set(errors)].slice(0,15), blocked_dependencies:blocked.slice(0,12),
    },null,2)+'\n');
  } finally {await browser.close();}
}
run().catch(e=>{console.error(e.message);process.exitCode=1;});
