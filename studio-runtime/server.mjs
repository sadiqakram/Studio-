import http from "node:http";
import {readFile} from "node:fs/promises";
import path from "node:path";
import {fileURLToPath} from "node:url";
export async function serve(){
 const root=path.dirname(fileURLToPath(import.meta.url));
 const server=http.createServer(async(req,res)=>{
  try {
   const p=path.resolve(root,"."+new URL(req.url,"http://localhost").pathname);
   if (!p.startsWith(root+path.sep)) throw Error("invalid path");
   const body=await readFile(p);
   const type=p.endsWith(".html")?"text/html":p.endsWith(".js")||p.endsWith(".mjs")?"text/javascript":"application/octet-stream";
   res.writeHead(200,{"Content-Type":type});res.end(body);
  }catch{res.writeHead(404);res.end();}
 });
 await new Promise(r=>server.listen(0,"127.0.0.1",r));
 return {url:"http://127.0.0.1:"+server.address().port+"/fixture.html",close:()=>new Promise(r=>server.close(r))};
}
