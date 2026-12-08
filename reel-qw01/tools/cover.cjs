// Cover: NODE_PATH=$(npm root -g) node tools/cover.cjs
// background = p2-rinse-gloss.mp4 @0.6 s (rinse stripping the foam off the hood, QuickWash van behind, plate blurred) + title/logo via Chromium.
const {execFileSync}=require('child_process'),path=require('path'),{chromium}=require('playwright');
const R=path.join(__dirname,'..');process.chdir(R);require('fs').mkdirSync('renders',{recursive:true});
const OUT='../dist/drafts/2026-12-08/quickwash/QW01-keep-your-sunday-cover.jpg';
execFileSync('ffmpeg',['-v','error','-y','-ss','0.6','-i','assets/footage/p2-rinse-gloss.mp4','-frames:v','1','renders/cover-bg.png']);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(R,'tools/cover.html'));await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:'renders/cover.png'});await b.close();
execFileSync('ffmpeg',['-v','error','-y','-i','renders/cover.png','-q:v','2',OUT]);console.log('ok',OUT);})();
