// CI-only: sample the isolated Xvfb display, independently of the page's paint
// notifications. No JPEG, transport acknowledgements or encoding on the hot path.
const {spawn,execFileSync}=require('node:child_process');
const fs=require('node:fs');
async function start(page){
  const display=process.env.DISPLAY;
  if(!process.env.GITHUB_ACTIONS||!/^:[0-9]+$/.test(display))throw Error('expected private Xvfb');
  await page.setContent('<body style="margin:0;background:#e70bea"></body>');
  await page.waitForTimeout(400);
  const raw=execFileSync('ffmpeg',['-v','error','-f','x11grab','-draw_mouse','0','-video_size','1600x1100','-i',display,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'],{maxBuffer:6400000});
  let start=-1;
  for(let j=0;j<raw.length;j+=3){
    if(raw[j]===231&&raw[j+1]===11&&raw[j+2]===234){start=j/3;break;}
  }
  if(start<0)throw Error('No test viewport');
  const x=start%1600,y=Math.floor(start/1600);
  console.log('Capture viewport',x,y);
  if(x+1360>1600||y+880>1100)throw Error('window outside test display');
  const rec=spawn('ffmpeg',['-loglevel','error','-copyts','-f','x11grab','-draw_mouse','0','-framerate','60','-video_size','1360x880','-i',display+'+'+x+','+y,'-c:v','copy','-f','nut','-y','screen.nut'],{stdio:['pipe','ignore','inherit']});
  const done=new Promise(resolve=>rec.once('exit',resolve));
  return async(epoch,audio)=>{
    rec.stdin.end('q\n');await done;
    const times=execFileSync('ffprobe',['-v','error','-show_entries','packet=pts_time','-of','csv=p=0','screen.nut'],{encoding:'utf8'}).trim().split('\n').map(Number);
    const origin=epoch/1000;
    const zero=origin-.6;
    const delay=zero-times[0];
    if(delay<0||delay>60)throw Error('bad screen clock '+[times[0],zero]);
    const at=times.filter(t=>t>=zero&&t<zero+10).map(t=>t-origin);
    fs.writeFileSync('review/video-times.json',JSON.stringify(at));
    fs.writeFileSync('seek.txt',String(delay));
    if(audio){
      fs.writeFileSync('take.webm',Buffer.from(audio[1],'base64'));
      fs.writeFileSync('offset.txt',String(audio[0]-zero));
    }
    console.log('Screen capture',delay,at.length);
  };
}
module.exports={start};
