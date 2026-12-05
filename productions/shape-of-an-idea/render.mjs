import http from 'node:http';import path from 'node:path';import {readFile,mkdir,writeFile,copyFile,readdir} from 'node:fs/promises';import {fileURLToPath} from 'node:url';import {chromium} from 'playwright';import {spawn} from 'node:child_process';import {once} from 'node:events';import assert from 'node:assert/strict';
const here=path.dirname(fileURLToPath(import.meta.url)),repo=path.resolve(here,'../..'),out=path.join(here,'out');await mkdir(out,{recursive:true});
const settings=JSON.parse(await readFile(path.join(here,'settings.json'),'utf8'));
const server=http.createServer(async(req,res)=>{try{const p=path.resolve(repo,'.'+new URL(req.url,'http://localhost').pathname);if(!p.startsWith(repo+path.sep))throw Error('path');const b=await readFile(p);const ext=path.extname(p);res.writeHead(200,{'Content-Type':{'.html':'text/html','.mjs':'text/javascript','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.ttf':'font/ttf','.otf':'font/otf'}[ext]||'application/octet-stream'});res.end(b);}catch{res.writeHead(404);res.end();}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const errors=[];
try {
 const page=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});page.on('pageerror',e=>errors.push(String(e)));
 async function load(face='amiri'){await page.goto('http://127.0.0.1:'+server.address().port+'/productions/shape-of-an-idea/index.html?face='+face);await page.waitForFunction(()=>window.ready||window.initError,{timeout:60000});assert.equal(await page.evaluate(()=>window.initError),undefined);}
 async function shot(frame){await page.evaluate(async f=>{window.clock.seek(f);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));},frame);return await page.screenshot({type:'png'});}
 await load();
 assert.equal(await page.evaluate(()=>window.inspect.slogan),'أفكارك ويا ورقة تتحول حقيقة');
 for(const t of (settings.reviewTimes||[.6,2.6,5.6,8.8,12.2,14.8,16.2,18.4,21.8]))await writeFile(path.join(out,'frame-'+t+'.png'),await shot(Math.round(t*30)));
 if(!settings.skipFontComparison){await load('noto');await writeFile(path.join(out,'font-noto.png'),await shot(264));await load();await writeFile(path.join(out,'font-amiri.png'),await shot(264));}
 if(settings.phase==='film'){
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-vcodec','png','-framerate','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',path.join(out,'silent.mp4')],{stdio:['pipe','inherit','inherit']});const done=once(ff,'close');
  for(let f=0;f<settings.duration*30;f++){const b=await shot(f);if(!ff.stdin.write(b))await once(ff.stdin,'drain');if(f%90===0)console.log('Rendered frame',f);}
  ff.stdin.end();assert.equal((await done)[0],0);
 }
 assert.deepEqual(errors,[]);
 await writeFile(path.join(out,'render-report.json'),JSON.stringify({settings,errors,view:await page.evaluate(()=>window.inspect)},null,2));
 for(const name of ['index.html','scene.mjs','render.mjs','prepare.py','mix.py','analyze_audio.py','CREDITS.md','AUDIO-NOTES.md','qa.py','README.md','BRIEF.md','settings.json','package.json','package-lock.json'])await copyFile(path.join(here,name),path.join(out,name));
 await copyFile(path.join(here,'node_modules/three/LICENSE'),path.join(out,'THREE-LICENSE.txt'));
} finally {await browser.close();await new Promise(r=>server.close(r));}
