import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../dist');
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png','.woff2':'font/woff2'};
let port=4173;
const server=http.createServer((req,res)=>{
  let name;try{name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);}catch{res.writeHead(400).end();return;}
  let file=path.resolve(root,'.'+(name==='/'?'/index.html':name));
  if(file!==root&&!file.startsWith(root+path.sep)){res.writeHead(403).end();return;}
  fs.stat(file,(err,st)=>{if(err||!st.isFile()){res.writeHead(404).end('Not found');return;}res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream','Cache-Control':'no-cache'});fs.createReadStream(file).pipe(res);});
});
server.on('error',e=>{if(e.code==='EADDRINUSE'&&port<4180){port++;server.listen(port,'127.0.0.1');}else{console.error(e.message);process.exit(1);}});
server.on('listening',()=>{const url=`http://127.0.0.1:${port}/`;console.log(`Horse ready: ${url}\nClose this window to stop the game.`);if(!process.argv.includes('--no-open'))spawn('cmd.exe',['/c','start','',url],{windowsHide:true,stdio:'ignore'});});
server.listen(port,'127.0.0.1');
