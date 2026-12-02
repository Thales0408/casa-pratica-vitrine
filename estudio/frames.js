// Uso: node frames.js spec.json outdir fps
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
  const [specPath,out,fpsArg]=process.argv.slice(2); const fps=+fpsArg||30;
  const spec=JSON.parse(fs.readFileSync(specPath,'utf8')); fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.goto('file://'+path.resolve(__dirname,'overlay.html'));
  await p.evaluate(s=>{window.SPEC=s},spec); await p.evaluate(()=>document.fonts.ready);
  const n=Math.round(spec.dur*fps); let prev=null, prevFile=null, shots=0;
  for(let i=0;i<n;i++){
    const f=path.join(out,String(i).padStart(5,'0')+'.png');
    const h=await p.evaluate(t=>window.renderAt(t), i/fps);
    if(h===prev){fs.copyFileSync(prevFile,f);continue;}
    await p.screenshot({path:f,omitBackground:true}); prev=h; prevFile=f; shots++;
  }
  await b.close(); console.log(`frames=${n} renderizados=${shots}`);
})();
