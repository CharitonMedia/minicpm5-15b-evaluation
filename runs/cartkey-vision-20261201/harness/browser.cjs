const {chromium}=require('/playwright');
const fs=require('node:fs/promises');
const path=require('node:path');
const http=require('node:http');

async function main(){
  const mode=process.argv[2];
  const urlPath=process.argv[3];
  const output='/proof';
  const types={'.html':'text/html;charset=utf-8','.json':'application/json','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.mp4':'video/mp4','.webm':'video/webm','.js':'application/javascript','.css':'text/css'};
  const server=http.createServer(async(req,res)=>{
    try{
      const url=new URL(req.url,'http://127.0.0.1');
      const pathname=decodeURIComponent(url.pathname);
      const file=path.resolve('/site','.'+pathname);
      if(!file.startsWith('/site/'))throw Error('Invalid path');
      const data=await fs.readFile(file);
      res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});
      res.end(data);
    }catch{res.writeHead(404);res.end('Missing file');}
  });
  await new Promise((resolve,reject)=>server.listen(0,'127.0.0.1',resolve).once('error',reject));
  const origin='http://127.0.0.1:'+server.address().port;
  let browser;
  try{
    browser=await chromium.launch({executablePath:'/chromium/chrome-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']});
    if(mode==='dashboard'){
      const page=await browser.newPage({viewport:{width:1400,height:900}});
      const errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      await page.goto(origin+urlPath,{waitUntil:'load',timeout:9000});
      const nav=page.locator('[data-design]');
      await nav.first().waitFor({timeout:5000});
      const count=await nav.count();
      await nav.first().click();
      await page.locator('iframe[src*="/001/"],iframe[src*="001/index.html"]').first().waitFor({timeout:5000});
      const first=await page.locator('[data-design-number]').innerText();
      await nav.last().click();
      await page.locator('iframe[src*="/100/"],iframe[src*="100/index.html"]').first().waitFor({timeout:5000});
      const last=await page.locator('[data-design-number]').innerText();
      const iframe=page.frameLocator('iframe');
      await iframe.locator('[data-scout-buy]').first().waitFor({timeout:5000});
      const summary=await page.locator('[data-design-summary]').innerText();
      const thumbs=await nav.locator('img').count();
      await page.screenshot({path:output+'/dashboard.jpg',type:'jpeg',quality:82});
      const troopNote=await page.getByText(/All profits support Scout Troop 660/i).first().isVisible();
      if(!troopNote) throw Error('The dashboard is missing the Scout Troop 660 note.');
      if(!await page.locator('a[href="/media-credits.html"]').first().isVisible()) throw Error('Media credits link is missing.');
      console.log(JSON.stringify({count,thumbs,first,last,summary,errors,troopNote}));
      return;
    }
    const results={};
    for(const [label,viewport] of [['desktop',{width:1280,height:860}],['mobile',{width:390,height:844}]]){
      const page=await browser.newPage({viewport,deviceScaleFactor:1});
      const errors=[];
      const external=[];
      const consoleErrors=[];
      page.on('console',message=>{if(message.type()==='error') consoleErrors.push(message.text().slice(0,200));});
      page.on('pageerror',e=>errors.push(e.message));
      page.on('response',response=>{
        if(response.status()>=400 && response.url().startsWith(origin+'/assets/stillroom/')){
          errors.push('Stillroom asset returned HTTP '+response.status());
        }
      });
      await page.route('**/*',route=>{
        const target=route.request().url();
        if (target.startsWith(origin+'/') || target.startsWith('data:')) return route.continue();
        external.push(target.slice(0,100));return route.abort();
      });
      await page.goto(origin+urlPath,{waitUntil:'load',timeout:9000});
      const state=await page.evaluate(()=>{
        const css=(element)=>{ const s=getComputedStyle(element); return [s.backgroundColor,s.color,s.fontFamily].map(a=>a.slice(0,80)); };
        const shape=(element)=>{const r=element.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(x=>Math.round(x));};
        const pick=(selector)=>Array.from(document.querySelectorAll(selector)).slice(0,9).map(element=>({text:element.innerText.trim().slice(0,95),box:shape(element),style:css(element)}));
        const photos=Array.from(document.images).filter(image=>image.currentSrc.includes('aldis-cart-key.webp')).map(image=>({loaded:image.complete&&image.naturalWidth>0,box:shape(image),alt:image.alt}));
        const videos=Array.from(document.querySelectorAll('video')).filter(video=>{const b=video.getBoundingClientRect(); return b.width>0&&b.height>0;}).map(video=>({url:video.currentSrc||video.src||video.querySelector('source[src]')?.src||'',label:video.getAttribute('aria-label')||'',context:video.closest('figure,section')?.innerText.trim().slice(0,500)||video.parentElement.innerText.trim().slice(0,350)}));
        return {title:document.title,videos,stylesheets:document.styleSheets.length,h1:pick('h1'),sections:pick('h2'),ctas:pick('[data-scout-buy]'),photo:photos,body:css(document.body),width:document.documentElement.scrollWidth,
                text:document.body.innerText.trim().slice(0,600),
                troopNote:/\ball profits support scout troop 660\b/i.test(document.body.innerText)};
      });
      const option={type:'jpeg',quality:72,animations:'disabled'};
      await page.screenshot({...option,path:output+'/'+label+'.jpg'});
      const cta=page.locator('[data-scout-buy]').first();
      let demo=false;
      if (await cta.isVisible()){
        try{
          await cta.click({timeout:2500});
          demo=await page.locator('[data-scout-feedback]').first().isVisible({timeout:1000});
        }catch(e){errors.push('CTA: '+e.message.split('\n')[0]);}
      }
      results[label]={...state,errors,external,demo,consoleErrors:[...new Set(consoleErrors)]};
      await page.close();
    }
    console.log(JSON.stringify(results));
  }finally{if(browser)await browser.close();server.close();}
}
main().catch(e=>{console.error(String(e)); process.exitCode=1;});
