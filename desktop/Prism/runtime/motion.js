/* Animation controller. All portrait movement goes through Cubism parameters. */
(function(P) {
  'use strict';
  const {sin,cos,exp,abs,min,max}=Math;
  const sat=x=>min(1,max(0,x));
  const clamp=(x,lo,hi)=>max(lo,min(hi,x));
  function ease(x){x=sat(x);return x*x*(3-2*x);}
  const lerp=(a,b,t)=>a+(b-a)*t;
  function layout(width,height){
    const w=1080*width/height;
    // Shoulder, skirt and the longest strand are all kept in frame. The veil
    // was painted past the old upper border specifically for squarer screens.
    const s=min(.906, w*.952/1762);
    const x1=1390-68, x2=1832-1390, gap=min(w*.023,48);
    const aim=.689-.027*ease((w-1870)/700)-.047*ease((w-2530)/1350);
    const fx=clamp(w*aim,x1*s+gap,w-x2*s-gap),y=1080-1080*s;
    return {w,s,x:fx-1390*s,y,fx,fy:y+300*s,wide:ease((w-2020)/1440),narrow:1-ease((w-850)/920)};
  }
  function rng(seed) {
    return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  }
  class Motion {
    constructor(model,options,random) {
      this.p=model.parameters;
      this.options=options;
      this.params=this.p.ids.map(n=>n.slice(5));
      this.base=Object.fromEntries(this.params.map((k,i)=>[k,this.p.defaultValues[i]]));
      this.random=random||Math.random;
      this.springs={};
      this.t=0;
      this.drift=0;
      this.change(0,true);
      this.nextBlink=1.85+this.random()*2.3;
      this.blink=-100;
      this.nextLook=.4+this.random()*1.5;
      this.look=[0,0];
      this.gaze=[0,0,-100];
      this.lastClick=-100;
      this.night=options.theme==='night'?1:0;
      this.power=options.strength/100;
      this.pointer=[0,0];
      this.fx=0;
      this.returnAt=Infinity;
    }
    react(){
      // Every click must have a visible result. Index 0 is reserved for rest.
      const choices=[];
      for(let i=1;i<PRISM_MODEL.poses.length;i++) if(i!==this.index) choices.push(i);
      this.change(choices[Math.floor(this.random()*choices.length)]);
      this.returnAt=this.t+4;
    }
    change(n,instant=false) {
      const i=clamp(Math.trunc(+n||0),0,PRISM_MODEL.poses.length-1);
      if(this.index===i && !instant) return;
      this.index=i;
      this.from=this.pose||this.base;
      this.to=Object.assign({},this.base,PRISM_MODEL.poses[i]);
      this.switchTime=this.t-(instant?5:0);
      if(instant) this.pose=this.to;
      else {
        if(i!==0) this.lastClick=this.t;
        // Winks and falling asleep already include a complete lid movement.
        // Never multiply these actions by the reopening half of a blink.
        this.blink=(i===5||i===2)?-100:this.t-.005;
        this.blinkScale=.93;
        this.nextBlink=this.t+2.43+this.random()*2.92;
        this.double=false;
      }
    }
    track(x,y) {
      this.gaze=[clamp(x/478,-1,1),clamp(-y/312,-1,1),this.t];
    }
    spring(name,goal,freq,damping,dt) {
      if(!this.springs[name]) this.springs[name]={x:goal,v:0};
      const a=this.springs[name];
      const count=Math.ceil(dt*100);
      for(let i=0;i<count;i++){
        const h=dt/count;
        a.v+=(freq*freq*(goal-a.x)-2*freq*damping*a.v)*h;
        a.x+=a.v*h;
      }
      return a.x;
    }
    eyelid(t) {
      const x=(t-this.blink)/(this.blinkScale||1);
      if(x<0 || x>.303) return 1;
      if(x<.082) return 1-ease(x/.082);
      if(x<.124) return 0;
      return ease((x-.124)/.179);
    }
    apply(values){
      const p=this.p;
      for (let i=0;i<p.count;i++) {
        const k=this.params[i];
        p.values[i]=clamp(values[k]??this.base[k],p.minimumValues[i],p.maximumValues[i]);
      }
    }
    update(dt) {
      const o=this.options, t=this.t+=dt;
      if(t>=this.returnAt){
        this.returnAt=Infinity;
        this.change(0);
      }
      const s=(...a)=>this.spring(...a,dt);
      this.power=lerp(this.power,o.strength/100,1-exp(-3*dt));
      this.night=lerp(this.night,o.theme==='night'?1:0,1-exp(-3.95*dt));
      if(this.night<.001) this.night=0;
      if(this.night>.999) this.night=1;
      const k=this.power;
      const elapsed=t-this.switchTime, a=ease(elapsed/(this.index===5?.61:.363));
      const b={};
      for(const key of this.params) b[key]=lerp(this.from[key],this.to[key],a);
      if(this.index===2) b.EyeROpen=lerp(this.from.EyeROpen,0,ease(elapsed/.162));
      if(this.index===5) {
        const fade=ease(elapsed/.47);
        b.EyeROpen=lerp(this.from.EyeROpen,0,fade);
        b.EyeLOpen=lerp(this.from.EyeLOpen,0,fade);
      }
      this.pose=b;
      const p=Object.assign({},b);
      if(t>=this.nextBlink){
        this.blink=t;
        this.blinkScale=.881+.267*this.random();
        this.double=!this.double && this.random()<.158;
        this.nextBlink=t+(this.double?.365+.092*this.random():2.55+this.random()*3.44);
      }
      if(t>=this.nextLook) {
        const phase=this.random()*6.2832,offset=.057+this.random()*.195;
        this.look=[cos(phase)*offset,sin(phase)*offset*.716];
        this.nextLook=t+.86+this.random()*2.94;
      }
      const responsiveness=o.gaze?(1-ease((t-this.gaze[2]-2.4)/3.2)):0;
      const wake=ease(.6*(b.EyeLOpen+b.EyeROpen));
      const gx=this.gaze[0]*responsiveness*wake,gy=this.gaze[1]*responsiveness*wake;
      const still=.73+.27*wake;
      const clickAge=t-this.lastClick;
      const kick=exp(-4.31*clickAge)*sin(10.32*clickAge);
      this.fx=exp(-3.64*clickAge);
      const rate=(.952+.055*sin(t*.137)+.065*cos(t*.346))*(.88+.12*wake);
      this.drift+=dt*rate;
      const q=this.drift;
      const phase=q*1.445+.205*sin(q*.491);
      const breath=.826*sin(phase)+.126*sin(phase*2+.71)+.083*cos(q*.487);
      p.Breath=.5+k*(.459*breath+.058*kick);
      const followX=s('fx',gx,5.5,.84), followY=s('fy',gy,5.3,.85);
      this.pointer=[followX,followY];
      p.AngleX+=k*still*(4.82*sin(q*.905)+2.3*cos(q*1.302)+11.6*followX-3.17*kick);
      p.AngleY+=k*still*(3.9*cos(q*.806+.6)+2.8*sin(phase-.39)+8.4*followY+8.98*kick);
      p.AngleZ+=k*still*(4.78*cos(q*.686-.73)+2.9*sin(q*1.25)+3.28*followX+4.6*kick);
      const down=1-.047*max(0,-gy)-.016*k*(1+sin(q*2.235));
      p.EyeLOpen*=this.eyelid(t)*down;
      p.EyeROpen*=this.eyelid(t-.008)*down;
      const focus=this.index===4?.45:1;
      p.EyeBallX+=s('ex',gx*.69*focus+this.look[0]*k*(1-.67*responsiveness),35,.91);
      p.EyeBallY+=s('ey',gy*.687*focus+this.look[1]*k*(1-.67*responsiveness),33,.93);
      const lift=(.068*breath+.032*cos(q*2.834)+.158*kick+.12*followY)*k;
      p.BrowLY+=lift;
      p.BrowRY+=lift*.89+.037*k*sin(q*1.927);
      p.BrowForm+=k*.079*sin(q*.857+.71);
      p.MouthOpenY+=k*(.057*sin(phase-.72)+.024*cos(q*2.713)+.07*kick);

      // Airflow reaches the roots first. Inertia and slightly different
      // damping ratios prevent the two tails and the ribbon moving in lockstep.
      const breeze=.578*sin(q*1.148)+.282*cos(q*1.792+.93)+.164*sin(q*.565-1.2);
      const wind=breeze+.137*followX+.146*kick;
      const pearl=s('pearl',wind+.132*cos(q*2.04),4.4,.661);
      const ink=s('ink',.74*wind+.279*sin(q*1.514+2.27),3.84,.766);
      p.TwinPearl=k*pearl;
      p.PearlTip=k*s('pearltip',.85*pearl+.27*sin(q*1.74+.31),2.97,.617);
      p.TwinInk=k*ink;
      p.InkTip=k*s('inktip',.957*ink+.308*cos(q*1.493+.86),2.85,.57);
      p.Fringe=k*s('fringe',.565*breeze+.241*sin(q*2.024+.44)-.27*followX,6.2,.58);
      p.Cap=k*s('cap',.627*ink+.25*sin(q*1.63+.8),4.3,.73);
      p.Sleeve=k*s('sleeve',.331*breath+.211*sin(q*.928+1.75)+.54*kick,7.34,.8);
      p.Skirt=k*s('skirt',.564*wind+.248*cos(q*1.218+1.62),2.64,.692);
      p.Ribbon=k*s('ribbon',.58*ink-.239*breath+.132*cos(q*2.45),4.66,.639);
      p.Glint=.55+k*(.224*sin(q*1.562)+.128*cos(q*2.42)+.084*sin(t*3.916)+.367*this.fx);
      this.apply(p);
    }
  }
  Object.assign(P,{Motion,layout,rng,lerp,sat,clamp,ease});
})(window.Prism);
