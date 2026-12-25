(function(){
  'use strict';
  const o = {
    theme:'day', gaze:true, strength:100, ambience:true,
    butterflies:true, quality:'auto', fps:30, paused:false
  };
  const params=new URLSearchParams(location.search);
  const P=window.Prism={options:o, qa:params.has('test')};
  function set(changes) {
    for(const k of ['theme','gaze','ambience','butterflies','quality','strength']) {
      if(changes[k]===undefined || changes[k]===null) continue;
      const v=changes[k];
      switch(k) {
        case 'theme': o.theme=(v==='night' || v==='1')?'night':'day'; break;
        case 'strength': if(Number.isFinite(+v)) o.strength=Math.min(150,Math.max(0,+v)); break;
        case 'quality': o.quality=['auto','native','eco'].includes(v)?v:'auto'; break;
        default: o[k]=v===true||v==='true'||v==='1'||v===1;
      }
    }
    if(P.changed) P.changed(changes);
  }
  P.set=set;
  window.wallpaperPropertyListener={
    applyUserProperties(properties) {
      let changes={};
      for(const k of Object.keys(properties)) if(properties[k]) changes[k]=properties[k].value;
      set(changes);
    },
    applyGeneralProperties(properties) {
      if(+properties.fps>0) o.fps=Math.max(1,Math.min(240,Number(properties.fps)));
    },
    setPaused(pause) {
      o.paused=!!pause;
      if(P.pause) P.pause();
    }
  };
  const args={};
  params.forEach((value,key)=>{args[key]=value;});
  set(args);
  if(o.theme==='night') document.documentElement.style.background='#101021';
})();
