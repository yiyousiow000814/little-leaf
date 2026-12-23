// A10. Live camera by default. Only the disposable review page supplies a baked cafe.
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
  if(!boot?.openingSky){root.remove();return;}
  const {sky,blue,clouds}=boot.openingSky;
  let windOffset=0;
  function takeSky(){
    const matrix=getComputedStyle(clouds[0].e).transform;
    windOffset=matrix==='none'?0:new DOMMatrixReadOnly(matrix).m41;
    for(const {e} of clouds){
      e.style.animation='none';e.style.left='0';e.style.top='0';
    }
    root.prepend(sky);
  }
  const hills=['#c6d9c7','#aecac0','#98bcb1','#a6c2a1'].map((color,i)=>{
    const e=node(sky,'canvas','top:0;left:50%;transform-origin:50% 50%;will-change:transform');
    e.style.display='none';e.width=1760;e.height=1200;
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
  haze.style.display="none";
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
    if(window.leafReviewRuns)bakeSparkles();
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
  // The optional review pack belongs to the matching disposable start only.
  // GPU uploads use unchanged native RGBA values. No movie decoder, rescaling
  // or interpolation of silhouettes. The live canvas stays underneath.
  let layer=null, renderer=null, clockIndex=-1, cursor=0;
  const w0=1360,h0=880;
  function createScene(){
    const runs=window.leafReviewRuns;
    if(!runs || innerWidth!==w0 || innerHeight!==h0 || runs[0]!==165)return false;
    layer=node(document.body,'canvas','position:fixed;left:0;top:0;z-index:7;visibility:hidden');
    layer.setAttribute('aria-hidden','true');layer.id='opening-world';
    layer.width=w0;layer.height=h0;
    // Compare the software copy path with the same compressed source.
    const usePixels=location.search.includes('pixels');
    const pixels=usePixels?layer.getContext('2d',{alpha:false,willReadFrequently:true}):null;
    const gl=usePixels?null:layer.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false});
    if(!pixels&&!gl){layer.remove();layer=null;return false;}
    if(gl){
    const program=gl.createProgram();
    function shader(type,text){
      const shader=gl.createShader(type);
      gl.shaderSource(shader,'#version 300 es\n'+text);gl.compileShader(shader);
      gl.attachShader(program,shader);
    }
    shader(gl.VERTEX_SHADER,'void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}');
    shader(gl.FRAGMENT_SHADER,'precision highp float;uniform highp sampler2D scene;out vec4 color;void main(){color=texelFetch(scene,ivec2(int(gl_FragCoord.x),879-int(gl_FragCoord.y)),0);}');
    gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS)){layer.remove();layer=null;return false;}
    gl.useProgram(program);gl.disable(gl.DITHER);
    const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,w0,h0);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    }
    const surface=new Uint32Array(w0*h0),bytes=new Uint8Array(surface.buffer);
    const frameImage=pixels?new ImageData(new Uint8ClampedArray(surface.buffer),w0,h0):null;
    renderer=t=>{
      const target=Math.min(502,Math.round(60*t));
      if(target<165 || clockIndex>=target)return;
      let low=surface.length,high=0;
      while(cursor<runs.length && runs[cursor]<=target){
        clockIndex=runs[cursor];const offset=runs[cursor+1]*w0;
        const end=cursor+runs[cursor+2];cursor+=4;
        if(offset){surface.copyWithin(0,offset);low=0;high=surface.length;}
        while(cursor<end){
          const pos=runs[cursor++],length=runs[cursor++];
          low=Math.min(low,pos);high=Math.max(high,pos+length);
          if(length<32){for(let i=0;i<length;i++)surface[pos+i]=runs[cursor++];}
          else {surface.set(runs.subarray(cursor,cursor+length),pos);cursor+=length;}
        }
      }
      if(blended){
        if(window.onReviewFrame)window.onReviewFrame(clockIndex,t,performance.now());
        return;
      }
      if(composite){low=0;high=surface.length;composite.canvas.remove();composite=null;}
      if(high>low){
        const row=Math.floor(low/w0),lines=Math.ceil(high/w0)-row;
        if(pixels)pixels.putImageData(frameImage,0,0,0,row,w0,lines);
        else gl.texSubImage2D(gl.TEXTURE_2D,0,0,row,w0,lines,gl.RGBA,gl.UNSIGNED_BYTE,bytes,row*w0*4);
      }
      if(gl)gl.drawArrays(gl.TRIANGLES,0,3);
      layer.style.visibility='visible';
      if(window.onReviewFrame)window.onReviewFrame(clockIndex,t,performance.now());
    };
    return true;
  }

  function flight(t){
    const i=Math.max(0,Math.min(frames.length-1,Math.round(t*60)-43));
    if(t>7.07){leaf.style.display="none";return;}
    const [sx,sy,x,y,sw,sh]=frames[i];
    if(i!==prev){ctx.clearRect(0,0,116,116);ctx.drawImage(atlas,sx,sy,sw,sh,0,0,sw,sh);prev=i;}
    const a=smooth(1.4,2.6,t),b=smooth(4.55,6.99,t);
    const base=lerp(width/692,Math.min(w/1360,h/880),a);
    const sxLand=lerp(base,anchor.scaleX,b),syLand=lerp(base,anchor.scaleY,b);
    const u=lerp(lerp(w*.5+(x-680)*width/692,w*x/1360,a),anchor.x+(x-640)*anchor.scaleX,b);
    const v=lerp(lerp(h*.416+(y-366)*width/692,h*y/880,a),anchor.y+(y-52)*anchor.scaleY,b);
    leaf.style.transform='translate3d('+u+'px,'+v+'px,0) scale('+sxLand+','+syLand+')';
    leaf.style.opacity=1-smooth(6.87,7.07,t);
  }
  function scenery(t){
    haze.style.display='';
    const dive=smooth(1.55,4.83,t),lens=1110/(1-.94*smooth(3.1,4.87,t));
    const horizon=440-lens*Math.tan((-31+61*dive)*Math.PI/180);
    const y=h*horizon/880;
    if(t>=2.15){
    const b=1+.4752*(1-smooth(3.25,4.82,t));
    // Project the real surface around the bottom centre, returning to identity.
    (layer||game).style.transformOrigin='50% 100%';
    (layer||game).style.transform=b===1?'':'matrix3d('+b+',0,0,0,0,'+b+',0,'+((1-b)/h)+',0,0,1,0,0,0,0,1)';
    }
    if(horizon<-500){sky.style.display='none';return;}
    const translate='translate3d(0,'+y+'px,0)';
    blue.style.transform=haze.style.transform=translate;
    for(const {e,x,y:v,w:span,d} of clouds){
      e.style.transform='translate3d('+(((x-680)*(1+.29*dive)+680+t*13)*w/1360+windOffset*(1-smooth(0,2,t)))+'px,'+((v+(horizon-1107)*d)*h/880)+'px,0)';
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
  const sparklePages=[];
  function bakeSparkles(){
    for(let i=0;i<84;i++){
      if(i%28===0){
        const page=document.createElement('canvas');
        page.width=440*7;page.height=272*4;sparklePages.push(page);
      }
      spark(i/60);
      sparklePages.at(-1).getContext('2d').drawImage(badge,(i%7)*440,Math.floor((i%28)/7)*272);
    }
    pen.clearRect(-110,-68,220,136);
  }
  // Only the projection interval needs the more expensive multi-layer blend.
  // Decode ahead in a bounded window and retain the live compositor as fallback.
  let composite=null, blended=false, decoded=new Map(), next=126;
  function queueBlend(index){
    const source=window.leafBlend;
    if(!source)return;
    for(const [key,bitmap] of decoded)if(key<index){bitmap.close();decoded.delete(key);}
    next=Math.max(next,index);
    const end=Math.min(290,index+32,next+1);
    while(next<=end){
      const key=next++;
      createImageBitmap(source[key]).then(bitmap=>{
        if(playing && renderer)decoded.set(key,bitmap);else bitmap.close();
      }).catch(()=>{});
    }
  }
  function presentBlend(index){
    if(!renderer||!window.leafBlend)return false;
    if(index>=1)queueBlend(Math.max(126,index));
    const bitmap=decoded.get(index);
    if(bitmap){
      if(!composite){
        const e=node(document.body,'canvas','position:fixed;left:0;top:0;z-index:7');
        e.width=w0;e.height=h0;
        composite=e.getContext('2d',{alpha:false,willReadFrequently:true});
      }
      composite.drawImage(bitmap,0,0);
      if(window.onBlendFrame)window.onBlendFrame(index,performance.now());
      composite.canvas.hidden=false;
      sky.style.visibility=layer.style.visibility='hidden';
      return true;
    }
    if(composite){
      composite.canvas.hidden=true;
      sky.style.visibility='visible';
      if(index>=165)layer.style.visibility='visible';
    }
    return false;
  }
  function tick(stamp){
    if(!playing)return;
    // Do not charge renderer warm-up to the visible flight.
    if(stamp!=null && !boot.isConnected && start===null)start=stamp;
    const t=start===null?0:Math.max(0,((stamp??performance.now())-start)/1000);
    const index=Math.round(60*t);
    blended=presentBlend(index);
    if(!blended&&(sky.style.display!=='none'||(layer||game).style.transform))scenery(t);
    if(renderer)renderer(t);
    if(title.style.display!=='none'){
      const a=smooth(1.46,2.56,t);
      title.style.opacity=1-a;welcome.style.opacity=1-a;
      title.style.transform='translate(-50%,-50%) translateY('+(-.186*h*a)+'px)';
      welcome.style.transform='translateY('+(-.186*h*a)+'px)';
      if(loading)loading.style.opacity=1-smooth(.08,1.18,t);
      if(t>=2.56){title.style.display=welcome.style.display='none';if(loading)loading.remove();}
    }
    flight(t);
    if(t>=6.90){
      const j=Math.min(83,Math.round((t-6.90)*60));
      pen.clearRect(-110,-68,220,136);
      if(sparklePages.length)pen.drawImage(sparklePages[Math.floor(j/28)],(j%7)*440,Math.floor((j%28)/7)*272,440,272,-110,-68,220,136);
      else spark(t-6.90);
    }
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
  function pin(x,y,sx,sy=sx){
    const scaleX=sx*w,scaleY=sy*w;
    anchor={x:x*w,y:y*h,scaleX,scaleY};
    badge.style.transform='translate('+(anchor.x-scaleX*110)+'px,'+(anchor.y-scaleY*68)+'px) scale('+scaleX+','+scaleY+')';
  }
  function begin(x,y,s,sy){
    if(!ready)return false;
    // Sample the live track before moving the sky. Do not copy status semantics,
    // waiting text, IDs or the activity glint into the non-interactive welcome.
    const bar=document.getElementById('status-progress');
    const box=bar && !bar.hidden ? bar.getBoundingClientRect() : null;
    takeSky();size();pin(x,y,s,sy);
    if(box && box.width>0 && box.height>0){
      const gap=Math.max(0,innerHeight*.91-box.bottom);
      loading=node(root,'div','left:50%;transform:translateX(-50%);bottom:calc(9% + '+gap+'px);width:min(70vw,320px);height:'+box.height+'px');
      loading.className='leaf-loading-fade-track';
      loading.setAttribute('aria-hidden','true');
    }
    playing=true;start=null;root.style.visibility='visible';tick();return true;
  }
  function stop(){
    cancelAnimationFrame(raf);playing=false;root.remove();
    game.style.transform='';(layer||game).style.transformOrigin='';
    atlas.removeAttribute('src');frames=null;
    if(composite)composite.canvas.remove();
    for(const bitmap of decoded.values())bitmap.close();
    decoded.clear();delete window.leafBlend;
    if(layer)layer.remove();
    renderer=null;layer=null;delete window.leafReviewRuns;
    delete window.LittleLeafMotion;
  }
  window.LittleLeafMotion={prepare,begin,stop,createScene,align(){start=null;},resize(x,y,s,sy){size();pin(x,y,s,sy);},time:()=>start===null?0:Math.max(0,(performance.now()-start)/1000)};
})();

