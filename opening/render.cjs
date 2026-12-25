// Renders frames of the opening animation to PNGs: node opening/render.cjs <out-dir> [first-last] ['{"param":1}']
const fs=require('fs'),path=require('path'),http=require('http'),puppeteer=require('puppeteer-core'),{chromePath,CHROME_ARGS}=require('../tools/chrome.cjs');
const HERE=__dirname; const out=process.argv[2]; const frames=(process.argv[3]||'1-71');
const [a,b]=frames.split('-').map(Number); const params=process.argv[4]?JSON.parse(process.argv[4]):null;
(async()=>{
 const srv=http.createServer((q,r)=>{const f=path.join(HERE,q.url.split('?')[0]); if(!fs.existsSync(f)){r.writeHead(404);return r.end();} r.writeHead(200); fs.createReadStream(f).pipe(r);});
 await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 const br=await puppeteer.launch({executablePath:chromePath(),headless:true,args:CHROME_ARGS});
 const p=await br.newPage(); await p.goto(`http://127.0.0.1:${srv.address().port}/opening.html`); await p.evaluate(()=>window.READY);
 if(params) await p.evaluate(o=>Object.assign(window.P,o),params);
 fs.mkdirSync(out,{recursive:true});
 for(let n=a;n<=(b||a);n++){const u=await p.evaluate(n=>window.renderAt(n),n); fs.writeFileSync(path.join(out,String(n).padStart(2,'0')+'.png'),Buffer.from(u.split(',')[1],'base64'));}
 await br.close(); srv.close();
})().catch(e=>{console.error(e);process.exit(1)});
