// Cover: node tools/cover.cjs  (needs playwright; NODE_PATH=$(npm root -g) if installed globally)
// background = h2-blast-door.mp4 @0.5 s (the rinse line on the dirty Durango door), title + logo via Chromium.
const {execFileSync}=require('child_process'),path=require('path'),{chromium}=require('playwright');
const R=path.join(__dirname,'..');process.chdir(R);require('fs').mkdirSync('renders',{recursive:true});
execFileSync('ffmpeg',['-v','error','-y','-ss','0.5','-i','assets/footage/h2-blast-door.mp4','-frames:v','1','renders/cover-bg.png']);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(R,'tools/cover.html'));await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:'renders/cover.png'});await b.close();
execFileSync('ffmpeg',['-v','error','-y','-i','renders/cover.png','-q:v','2','../dist/quickwash-winter-prep-cover.jpg']);console.log('ok');})();
