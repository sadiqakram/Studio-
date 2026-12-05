import {chromium} from "playwright";
import {serve} from "./server.mjs";
import {mkdir} from "node:fs/promises";
import {spawnSync} from "node:child_process";
import assert from "node:assert/strict";
const out=process.env.OUTPUT||"out";
await mkdir(out+"/rgba",{recursive:true});
const server=await serve();
const browser=await chromium.launch({headless:true,args:["--no-sandbox"]});
try{
 const page=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 await page.goto(server.url);
 await page.waitForFunction(()=>window.ready||window.initError);
 assert.equal(await page.evaluate(()=>window.initError),undefined);
 for(let f=0;f<60;f++){
  await page.evaluate(async f=>{window.clock.seek(f);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));},f);
  await page.screenshot({path:out+"/rgba/"+String(f).padStart(4,"0")+".png",omitBackground:true});
 }
}finally{await browser.close();await server.close();}
const r=spawnSync("ffmpeg",["-v","error","-y","-framerate","30","-i",out+"/rgba/%04d.png","-c:v","libvpx-vp9","-pix_fmt","yuva420p","-crf","21","-b:v","0","-auto-alt-ref","0","-threads","4",out+"/transparent.webm"],{stdio:"inherit"});
assert.equal(r.status,0);
