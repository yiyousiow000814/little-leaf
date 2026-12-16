// A10. Camera space only: no map samples, player data or recorded restaurant.
(() => {
  'use strict';
  const game = document.getElementById('canvas');
  const boot = document.getElementById('status');
  const logo = document.getElementById('status-splash');
  const smooth = (a,b,t) => {const x=Math.min(1,Math.max(0,(t-a)/(b-a)));return x*x*(3-2*x)};
  const lerp = (a,b,t) => a+(b-a)*t;
  const node = (parent,tag,css) => {
    const e=document.createElement(tag);
    e.style.cssText='position:absolute;pointer-events:none;'+css;
    parent.append(e);return e;
  };
  const root=node(document.body,'div','inset:0;position:fixed;overflow:hidden;z-index:8;visibility:hidden;contain:strict');
  root.setAttribute('aria-hidden','true');
  const sky=node(root,'div','inset:0;overflow:hidden;will-change:transform');
  const blue=node(sky,'div','width:100%;height:182%;top:-150%;background:linear-gradient(#82c1dd 0%,#b4dce6 40%,#fff1cb 81%,#fbeecd 96%);will-change:transform');
  const sun=node(blue,'div','width:60vh;height:60vh;left:78%;top:32.78%;transform:translate(-50%,-50%);background:radial-gradient(#fffbe0 13.7%,#ffecaab0 14%,transparent 69%)');
  const clouds=[[-45,150,274,1],[1190,305,194,1],[752,608,175,1],[-266,854,574,1.36],[1050,990,580,1.46]].map(([x,y,w,d])=>{
    const e=node(sky,'canvas','top:0;left:0;will-change:transform');
    e.width=520;e.height=224;
    const g=e.getContext('2d');g.fillStyle='#fffdf0';g.filter='blur(9px)';
    g.beginPath();
    for(const [u,v,r] of [[91,146,45],[148,123,63],[217,96,87],[307,122,69],[380,147,44],[427,164,24]]){
      g.moveTo(u+r,v);g.arc(u,v,r,0,2*Math.PI);
    }
    g.moveTo(476,174);g.ellipse(255,174,220,30,0,0,2*Math.PI);g.fill();
    e.style.opacity='.76';return {e,x,y,w,d};
  });
  const hills=['#c6d9c7','#aecac0','#98bcb1','#a6c2a1'].map((color,i)=>{
    const e=node(sky,'canvas','top:0;left:50%;transform-origin:50% 50%;will-change:transform');
    e.width=1760;e.height=1200;
    let ridge=600;
    const g=e.getContext('2d'),dist=[137,92,62,39][i];
    g.fillStyle=color;g.beginPath();g.moveTo(0,1200);
    for(let x=-880;x<=880;x+=2){
      const u=x*dist/1110;
      const crest=600-1110*(.057*Math.sin(u*.047+2*i)+.026*Math.sin(.121*u+i*4)+.009*Math.sin(.29*u)+.054*Math.abs(x)/680);
      ridge=Math.min(ridge,crest);g.lineTo(x+880,crest);
    }
    g.lineTo(1760,1200);g.fill();return {e,dist,ridge};
  });
  const haze=node(sky,'div','top:-26%;height:84%;width:100%;background:linear-gradient(transparent,#fff3cf80 42%,#c6d5ad 91%);will-change:transform');
  const title=node(root,'canvas','left:50%;top:41.6%;transform:translate(-50%,-50%);will-change:opacity,transform');
  const welcome=node(root,'div','width:100%;color:#735f43;text-align:center;font:700 clamp(14px,2.6vh,24px) system-ui');
  welcome.textContent='Welcome to';
  const leaf=node(root,'canvas','left:0;top:0;transform-origin:0 0;will-change:transform');
  leaf.width=leaf.height=116;
  const ctx=leaf.getContext('2d');
  const badge=node(root,'canvas','left:0;top:0;width:220px;height:136px;transform-origin:0 0');
  badge.width=440;badge.height=272;
  const pen=badge.getContext('2d');pen.scale(2,2);pen.translate(110,68);
  const atlas=new Image();
  let frames,ready=false,playing=false,start=0,raf=0,loading,anchor,prev=-1,w,h,width;
  function size(){
    w=innerWidth;h=innerHeight;width=Math.min(w*.918,h*.7864,783);
    title.style.width=width+'px';title.style.height=width*518/783+'px';
    welcome.style.top=(.416*h-width*259/783-25)+'px';
    for(const {e,w:span} of clouds)e.style.width=span*w/1360+'px';
  }
  function prepare(encoded,index){
    if(!boot || !logo || !game)return;
    frames=JSON.parse(index);
    atlas.src='data:image/webp;base64,'+encoded;
    Promise.all([logo.decode(),atlas.decode()]).then(()=>{
      if(!root.isConnected)return;
      title.width=783;title.height=518;
      const g=title.getContext('2d');g.drawImage(logo,0,0,783,518);
      g.beginPath();
      for(const [x,y] of [[661,440],[666,430],[683,425],[721,446],[735,517],[673,517],[659,465],[660,452]])g.lineTo(x,y);
      g.closePath();g.clip();g.clearRect(0,0,783,518);
      ready=true;
    }).catch(()=>stop());
  }
  function flight(t){
    const i=Math.max(0,Math.min(frames.length-1,Math.round(t*60)-43));
    if(t>7.07){leaf.style.display="none";return;}
    const [sx,sy,x,y,sw,sh]=frames[i];
    if(i!==prev){ctx.clearRect(0,0,116,116);ctx.drawImage(atlas,sx,sy,sw,sh,0,0,sw,sh);prev=i;}
    const a=smooth(1.4,2.6,t),b=smooth(4.55,6.99,t);
    const scale=lerp(lerp(width/692,Math.min(w/1360,h/880),a),anchor.scale,b);
    const u=lerp(lerp(w*.5+(x-680)*width/692,w*x/1360,a),anchor.x+(x-640)*anchor.scale,b);
    const v=lerp(lerp(h*.416+(y-366)*width/692,h*y/880,a),anchor.y+(y-52)*anchor.scale,b);
    leaf.style.transform='translate3d('+u+'px,'+v+'px,0) scale('+scale+')';
    leaf.style.opacity=1-smooth(6.87,7.07,t);
  }
  function scenery(t){
    const dive=smooth(1.55,4.83,t),lens=1110/(1-.94*smooth(3.1,4.87,t));
    const horizon=440-lens*Math.tan((-31+61*dive)*Math.PI/180);
    const y=h*horizon/880;
    if(t>=2.15){
    const b=1+.4752*(1-smooth(3.25,4.82,t));
    // Project the real surface around the bottom centre, returning to identity.
    game.style.transformOrigin='50% 100%';
    game.style.transform=b===1?'':'matrix3d('+b+',0,0,0,0,'+b+',0,'+((1-b)/h)+',0,0,1,0,0,0,0,1)';
    }
    if(horizon<-500){sky.style.display='none';return;}
    const translate='translate3d(0,'+y+'px,0)';
    blue.style.transform=haze.style.transform=translate;
    for(const {e,x,y:v,w:span,d} of clouds){
      e.style.transform='translate3d('+(((x-680)*(1+.29*dive)+680+t*13)*w/1360)+'px,'+((v+(horizon-1107)*d)*h/880)+'px,0)';
    }
    hills.forEach(({e,dist,ridge},i)=>{
      const offset=(11.6-5.3*dive)*(.05+.15*i)*lens/(dist-7*dive);
      if(y+offset*h/880+(ridge-601)*h/880*lens/1110>h+2){e.style.display='none';return;}
      e.style.display='';
      e.style.transform='translate3d(-50%,'+(y+offset*h/880-600)+'px,0) scale('+(w/1360*lens/1110*dist/(dist-7*dive))+','+(h/880*lens/1110)+')';
    });
    const cut=100*horizon/880;
    if(t<2.15)return;
    sky.style.maskImage=horizon>880?'none':'linear-gradient(black '+(cut+3)+'%,#000e '+(cut+14)+'%,#0008 '+(cut+30)+'%,transparent '+(cut+57)+'%)';

  }
  function star(x,y,s,p){
    if(p<=.001)return;
    const g=pen.createRadialGradient(x,y,0,x,y,s*2.6);
    g.addColorStop(0,'#fff493');g.addColorStop(.48,'#ffc34270');g.addColorStop(1,'#ffcb4900');
    pen.globalAlpha=p;pen.fillStyle=g;pen.fillRect(x-s*3,y-s*3,6*s,6*s);
    pen.fillStyle='#fffde1';pen.beginPath();
    for(let i=0;i<8;i++){const r=s*(i%2?.19:1);pen.lineTo(x+.76*r*Math.cos(i*Math.PI/4),y+r*Math.sin(i*Math.PI/4));}
    pen.closePath();pen.fill();pen.globalAlpha=1;
  }
  function spark(t){
    pen.clearRect(-110,-68,220,136);
    const u=smooth(.02,.22,t);
    star(52,20,13,smooth(0,.07,t)*(1-smooth(.08,.36,t)));
    star(51*(1-u),19*(1-u)-17*Math.sin(Math.PI*u),7,Math.sin(Math.PI*u));
    star(0,0,16,smooth(.08,.19,t)*(1-smooth(.2,.56,t)));
    for(const side of [-1,1]){
      const q=smooth(.12,.55,t);
      star(side*48*q,3*Math.sin(q*2*Math.PI),9,Math.sin(Math.PI*q));
      [[37,-37,.81,8],[56,-22,.65,5],[68,-43,.90,6],[34,29,.67,5],[62,20,.85,7],[78,-6,.71,4]].forEach(([x,y,d,s],i)=>{
        const v=(t-.23-.034*i-(side<0?.04:0))/d;
        if(v<=0||v>=1)return;
        const k=v*(2-v);
        star(side*(24+(x-24)*k+4*Math.sin(Math.PI*v)),y*k+10*v*v,s*(.4+.75*Math.sin(Math.PI*v)),Math.sin(Math.PI*v)**1.4);
      });
    }
  }
  function tick(){
    if(!playing)return;
    const t=(performance.now()-start)/1000;
    if(sky.style.display!=='none'||game.style.transform)scenery(t);
    if(title.style.display!=='none'){
      const a=smooth(1.46,2.56,t);
      title.style.opacity=1-a;welcome.style.opacity=1-a;
      title.style.transform='translate(-50%,-50%) translateY('+(-.186*h*a)+'px)';
      welcome.style.transform='translateY('+(-.186*h*a)+'px)';
      if(loading)loading.style.opacity=1-smooth(.08,1.18,t);
      if(t>=2.56){title.style.display=welcome.style.display='none';if(loading)loading.remove();}
    }
    flight(t);
    if(t>=6.90)spark(t-6.90);
    if(t>=6 && t<7.05){
      pen.clearRect(-16,-14,32,28);
      pen.globalAlpha=smooth(6,6.66,t)*(1-smooth(6.9,7.05,t));
      pen.strokeStyle=pen.fillStyle='#ffe7a0';pen.lineWidth=1.3;
      pen.beginPath();pen.moveTo(-10,8);pen.quadraticCurveTo(0,5,10,8);pen.moveTo(0,7);pen.lineTo(-1,-1);pen.stroke();
      for(const d of [-1,1]){pen.beginPath();pen.ellipse(d*5,-3,6,3,d*-.7,0,Math.PI*2);pen.fill();}
      pen.globalAlpha=1;
    }
    if(t<8.48)raf=requestAnimationFrame(tick);
  }
  function pin(x,y,scale){
    anchor={x:x*w,y:y*h,scale:scale*w};
    badge.style.transform='translate('+(anchor.x-anchor.scale*110)+'px,'+(anchor.y-anchor.scale*68)+'px) scale('+anchor.scale+')';
  }
  function begin(x,y,s){
    if(!ready)return false;
    size();pin(x,y,s);
    loading=document.getElementById('status-loading')?.cloneNode(true);
    if(loading){loading.removeAttribute('id');loading.style.cssText='position:absolute;left:50%;transform:translateX(-50%);bottom:9%;width:min(70vw,320px);text-align:center';root.appendChild(loading);}
    playing=true;start=performance.now();root.style.visibility='visible';tick();return true;
  }
  function stop(){
    cancelAnimationFrame(raf);playing=false;root.remove();
    game.style.transform='';game.style.transformOrigin='';
    atlas.removeAttribute('src');frames=null;
    delete window.LittleLeafMotion;
  }
  window.LittleLeafMotion={prepare,begin,stop,resize(x,y,s){size();pin(x,y,s);},time:()=> (performance.now()-start)/1000};
})();

