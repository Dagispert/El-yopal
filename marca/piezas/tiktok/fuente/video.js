// Graba fin-de-ano.html fotograma a fotograma y monta el MP4 (1080 × 1920, 60 fps).
// Uso: node video.js            → ../fin-de-ano-tiktok.mp4
//      node video.js 0.5 1 3.2  → solo esos segundos, en PNG, en la carpeta $SALIDA
const path=require('path'),fs=require('fs'),os=require('os'),{execFileSync}=require('child_process');
const {chromium}=require('playwright');
const FPS=60,DUR=18,N=Math.min(6,os.cpus().length),mira=process.argv.slice(2).map(Number);
const tmp=process.env.SALIDA||fs.mkdtempSync(path.join(os.tmpdir(),'yopal-'));fs.mkdirSync(tmp,{recursive:true});
(async()=>{
  const b=await chromium.launch(),lista=mira.length?mira:[...Array(FPS*DUR)].map((_,i)=>i/FPS);
  await Promise.all([...Array(N)].map(async(_,k)=>{
    const p=await b.newPage({viewport:{width:1080,height:1920}});
    await p.goto('file://'+path.join(__dirname,'fin-de-ano.html#fotograma'));
    await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())).then(()=>Promise.all([...document.images].map(i=>i.decode()))));
    if(!await p.evaluate(()=>['900 20px Sansita','20px "Caveat Brush"','500 20px Figtree'].every(f=>document.fonts.check(f))&&document.fonts.size>0))throw Error('faltan las tipografías');
    for(let i=k;i<lista.length;i+=N){await p.evaluate(t=>pinta(t),lista[i]);
      await p.screenshot(mira.length?{path:path.join(tmp,`m${String(i).padStart(2,'0')}.png`)}:{path:path.join(tmp,`f${String(i).padStart(4,'0')}.jpg`),type:'jpeg',quality:97})}
  }));await b.close();
  if(mira.length)return;
  execFileSync(process.env.FFMPEG||'ffmpeg',['-y','-loglevel','error','-framerate',FPS,'-i',path.join(tmp,'f%04d.jpg'),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',path.join(__dirname,'..','fin-de-ano-tiktok.mp4')]);
  fs.rmSync(tmp,{recursive:true});
})();
