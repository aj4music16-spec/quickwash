// Cover: NODE_PATH=$(npm root -g) node tools/cover.cjs   (Playwright Chromium)
// background = hA-rim-brush.mp4 @1.2 s (detail brush in the wheel), title + real DetailerOS app icon.
const {execFileSync}=require('child_process'),path=require('path'),{chromium}=require('playwright');
const R=path.join(__dirname,'..');process.chdir(R);require('fs').mkdirSync('renders',{recursive:true});
execFileSync('ffmpeg',['-v','error','-y','-ss','1.2','-i','assets/footage/hA-rim-brush.mp4','-frames:v','1','renders/cover-bg.png']);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(R,'tools/cover.html'));await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:'renders/cover.png'});await b.close();
execFileSync('ffmpeg',['-v','error','-y','-i','renders/cover.png','-q:v','2','../dist/drafts/2026-12-08/detaileros/OS01-how-much-cover.jpg']);console.log('ok');})();
