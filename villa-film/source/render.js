const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
 const [k,K,total,fps,outDir]=[+process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5],process.argv[6]]; const w=1920,h=1080;
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:w,height:h}});
 p.on('pageerror',e=>console.log('PE',String(e).slice(0,300)));
 await p.goto(`http://localhost:8765/index.html?w=${w}&h=${h}`);
 await p.waitForFunction('window.__ok||window.__err',null,{timeout:180000});
 const err=await p.evaluate('window.__err'); if(err){console.log('ERR',err);process.exit(1);}
 fs.mkdirSync(outDir,{recursive:true});
 for(let n=k;n<total;n+=K){ const f=`${outDir}/f${String(n).padStart(5,'0')}.jpg`; if(fs.existsSync(f)) continue;
   const T=n/fps; const d=await p.evaluate(T=>window.__api.frameAt(T),T); fs.writeFileSync(f+'.tmp',Buffer.from(d.split(',')[1],'base64')); fs.renameSync(f+'.tmp',f); }
 await b.close(); console.log('worker',k,'done'); })();
