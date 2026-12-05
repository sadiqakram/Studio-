import {chromium} from "playwright";
import {serve} from "./server.mjs";
import {createHash} from "node:crypto";
import assert from "node:assert/strict";
import {mkdir,writeFile,readFile} from "node:fs/promises";
const output=process.env.OUTPUT||"out";
await mkdir(output,{recursive:true});
const server=await serve();
const browser=await chromium.launch({headless:true,args:["--no-sandbox"]});
const hash=b=>createHash("sha256").update(b).digest("hex");
try{
 const errors=[];
 const page=await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 page.on("pageerror",e=>errors.push(String(e)));
 await page.goto(server.url);
 await page.waitForFunction(()=>window.ready||window.initError);
 assert.equal(await page.evaluate(()=>window.initError),undefined);
 async function shot(f){
  await page.evaluate(async f=>{window.clock.seek(f);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));},f);
  return await page.screenshot({omitBackground:true,animations:"allow"});
 }
 const order=[0,17,59,17,0,41,59,41];
 const hashes={};const observations=[];
 for(const f of order){
   const b=await shot(f);const h=hash(b);
   await writeFile(output+"/seek-"+observations.length+"-"+f+".png",b);
   if(hashes[f])assert.equal(h,hashes[f],"Non-deterministic repeat at "+f);
   hashes[f]=h; observations.push({frame:f,sha256:h});
 }
 assert.equal(new Set(Object.values(hashes)).size,4,"Every sampled time should differ");
 // Test each engine separately, not only the combined pixel output.
 async function states(f){
  await page.evaluate(async f=>{window.clock.seek(f);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));},f);
  return await page.evaluate(()=>({
    gsap:document.querySelector("#rule").style.transform,
    lottie:Array.from(document.querySelectorAll("#lottie svg path")).map(p=>[p.getAttribute("d"),p.getAttribute("stroke-dasharray"),p.getAttribute("stroke-dashoffset")])
  }));
 }
 const begin=await states(0),end=await states(59),again=await states(0);
 assert.notEqual(begin.gsap,end.gsap,"GSAP track static");
 assert.ok(begin.lottie.length>0,"No SVG path");
 assert.notDeepEqual(begin.lottie,end.lottie,"Lottie path did not animate");
 assert.deepEqual(begin,again,"Engine state failed reverse seek");
 assert.deepEqual(errors,[]);
 for(const f of [0,17,41,59])await writeFile(output+"/frame-"+f+".png",await shot(f));
 const pkg=JSON.parse(await readFile("package.json","utf8"));
 await writeFile(output+"/runtime-test.json",JSON.stringify({versions:pkg.dependencies,observations,eachEngineChanges:true,reverseSeek:true,pixelDeterminism:true,errors,viewport:[540,960]},null,2));
 console.log("PASS: independent GSAP and Lottie motion, repeated and reverse frame seeks, equal PNG hashes");
}finally{await browser.close();await server.close();}
