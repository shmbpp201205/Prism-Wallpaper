(function(P) {
  'use strict';
  const canvas=document.querySelector('canvas'), output=document.querySelector('output');
  const o=P.options;
  const prefs={alpha:false,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:P.qa,
    premultipliedAlpha:true,powerPreference:innerWidth*innerHeight*(devicePixelRatio||1)**2>12582912?
      'high-performance':'default',desynchronized:false};
  let gl,scene,portrait,motion,L,limit,texMax,texPending=false,active=false;
  let last=0,tick=0,raf=0,dirty=true,loaded=false;
  let instance,starting,refreshing,revision=0;
  function fail(err) {
    if(gl && gl.isContextLost()) return;
    P.error=String(err.message||err);
    output.textContent='棱光　'+P.error+'。请确认解压了整个工程，并已开启浏览器硬件加速。';
    console.error(err);
    active=false;
  }
  function resize(){
    const width=Math.max(1,innerWidth),height=Math.max(1,innerHeight);
    L=P.view=P.layout(width,height);
    let d=Math.min(devicePixelRatio||1,limit/width,limit/height,Math.sqrt(7680*4320/(width*height)));
    if(o.quality==='eco') d=Math.min(d,Math.sqrt(1920*1080/(width*height)),1440/height);
    const w=Math.round(width*d),h=Math.round(height*d);
    if(canvas.width!==w || canvas.height!==h) {
      canvas.width=w; canvas.height=h;
      gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
    }
    dirty=false;
    if(loaded && (textureSize()!==portrait.size || propSize()!==scene.size)) reloadAtlases().catch(fail);
  }
  function textureSize(){
    return texMax>=4096 && (o.quality==='native'||(o.quality==='auto'&&canvas.height*L.s>=1100))?4096:2048;
  }
  function propSize(){
    return texMax>=4096 && o.quality!=='eco'?4096:2048;
  }
  function reloadAtlases(){
    if(texPending) return refreshing;
    texPending=true;
    const my=revision;
    refreshing=(async()=>{
      while(my===revision && (portrait.size!==textureSize() || scene.size!==propSize())) {
        if(portrait.size!==textureSize()) await portrait.load(textureSize());
        if(my===revision && scene.size!==propSize()) await scene.loadProps(propSize());
      }
    })().finally(()=>{texPending=false;});
    return refreshing;
  }
  function render(){
    if(dirty) resize();
    portrait.update();
    gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
    scene.background(L,motion);
    portrait.draw(L,motion.night);
    scene.foreground(L,motion,portrait.anchors);
    P.frames++;
  }
  function schedule(){
    if(!raf && !P.qa && active && !o.paused && !document.hidden) raf=requestAnimationFrame(frame);
  }
  function frame(now){
    raf=0;
    if(!active || o.paused || document.hidden) return;
    const period=1000/o.fps;
    if(tick-now>period*1.5) tick=now;
    if(!last || now+.2>=tick || dirty) {
      const dt=last?Math.min(1,(now-last)/1000):1/60;
      if(!last || now-tick>period || dirty) tick=now;
      tick+=period; last=now;
      try{
        const steps=Math.max(1,Math.ceil(dt*30));
        for(let i=0;i<steps;i++) motion.update(dt/steps);
        render();
      }catch(e){fail(e);}
    }
    schedule();
  }
  P.pause=()=>{
    last=tick=0;
    if(raf) cancelAnimationFrame(raf);
    raf=0;
    schedule();
  };
  document.addEventListener('visibilitychange',P.pause);
  window.addEventListener('resize',()=>{dirty=true;});
  function report(){
    if(parent!==window) parent.postMessage({type:'prism-state',options:o,ready:loaded},'*');
  }
  P.changed=function(ch){
    if('quality' in ch) dirty=true;
    report();
  };
  addEventListener('message',e=>{
    if(parent===window || e.source!==parent || !e.data || e.data.type!=='prism-control') return;
    if(e.data.values) P.set(e.data.values);
    if(typeof e.data.pause==='boolean') wallpaperPropertyListener.setPaused(e.data.pause);
    report();
  });
  function toLocal(e){
    const f=portrait.face;
    const x=(e.clientX*L.w/innerWidth-L.x)/L.s-f.x;
    const y=(e.clientY*1080/innerHeight-L.y)/L.s-f.y;
    return [x,y];
  }
  function onFace(x,y){
    const u=x*.93969-y*.34202,v=x*.34202+y*.93969;
    return (u/99)**2+((v+2)/88)**2<=1 && v<70;
  }
  addEventListener('mousemove',e=>{
    if(!loaded) return;
    const [x,y]=toLocal(e);
    motion.track(x,y);
    canvas.style.cursor=onFace(x,y)?'pointer':'default';
  });
  document.documentElement.addEventListener('mouseleave',()=>{if(motion) motion.gaze[2]=-100;});
  let press=false;
  function click(e) {
    if(!loaded || e.button!==0 || o.paused) return;
    if(onFace(...toLocal(e))) motion.react();
  }
  // Some hosts only deliver mouse-down, some accessibility tools only click.
  addEventListener('mousedown',e=>{press=e.button===0; click(e);});
  addEventListener('click',e=>{if(!press) click(e); press=false;});
  addEventListener('keydown',e=>{
    if(e.repeat||e.ctrlKey||e.altKey||e.metaKey) return;
    if(e.code==='KeyT') P.set({theme:o.theme==='day'?'night':'day'});
  });
  canvas.addEventListener('webglcontextlost',e=>{
    e.preventDefault();
    revision++;
    active=loaded=P.ready=false;
    if(raf) cancelAnimationFrame(raf);
    raf=last=tick=0;
  });
  canvas.addEventListener('webglcontextrestored',async()=>{
    // Retain the loaded Cubism Core and its parameters. Only the lost GPU
    // objects need recreating. No navigation or access to a server is needed.
    const my=revision;
    await Promise.allSettled([starting,refreshing]);
    if(my!==revision || gl.isContextLost()) return;
    starting=init(my);
    starting.catch(fail);
  });
  async function init(my) {
    gl=canvas.getContext('webgl2',prefs)||canvas.getContext('webgl',prefs);
    if(!gl) throw Error('无法创建 WebGL 画布');
    P.gl=gl;
    limit=Math.min(8192,gl.getParameter(gl.MAX_RENDERBUFFER_SIZE),...gl.getParameter(gl.MAX_VIEWPORT_DIMS));
    texMax=gl.getParameter(gl.MAX_TEXTURE_SIZE);
    if(texMax<2048) throw Error('显卡需要支持 2048 像素纹理');
    resize();
    if(!instance) instance=await P.openModel();
    if(my!==revision) return;
    instance.model.parameters.values.set(instance.model.parameters.defaultValues);
    instance.model.update();
    portrait=P.portrait=new P.Portrait(gl,instance);
    if(!motion) motion=P.motion=new P.Motion(portrait.model,o,P.qa?P.rng(0x197606):undefined);
    scene=P.scene=new P.Scene(gl);
    const tasks=await Promise.allSettled([reloadAtlases(),scene.load()]);
    if(my!==revision) return;
    for(const job of tasks) if(job.status==='rejected')throw job.reason;
    if(dirty) {resize(); await reloadAtlases();}
    if(my!==revision) return;
    motion.night=o.theme==='night'?1:0;
    motion.update(0);
    output.textContent='';
    P.error=null;
    P.frames=0;
    render();
    loaded=active=P.ready=true;
    if(P.qa) P.test={
      render, resize,
      step(dt){
        let steps=Math.max(1,Math.ceil(dt*60));
        for(let i=0;i<steps;i++) motion.update(dt/steps);
        render();
      },
      still(expression=0,values={},night=0){
        motion.change(expression,true); motion.night=night;
        motion.apply({...motion.pose,...values});render();
      },
      status(){
        const p=portrait.model.parameters,face=portrait.face;
        return {w:gl.drawingBufferWidth,h:gl.drawingBufferHeight,texture:portrait.size,pending:texPending,
          face:[(L.x+L.s*face.x)/L.w*innerWidth,(L.y+L.s*face.y)/1080*innerHeight],layout:L,
          values:Array.from(p.values),expression:motion.index,night:motion.night,err:gl.getError()};
      }
    };
    report();
    schedule();
  }
  starting=init(revision);
  starting.catch(fail);
})(window.Prism);
