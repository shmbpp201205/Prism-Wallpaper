/* The two skies and all decorative materials are Photoshop plates. Camera,
   silk strips, wing hinges and depth passes are recomputed in screen space. */
(function(P){
  'use strict';
  const {sin,cos,sqrt,abs,min,max,PI,pow}=Math;
  const {lerp:mix,ease,sat,clamp}=P;
  const deg=PI/180;
  const xyvert=`
    precision highp float;
    attribute vec2 a_xy;
    varying vec2 v_uv;
    void main() {
      gl_Position=vec4(a_xy,0.,1.);
      v_uv=vec2(.5+.5*a_xy.x,.5-.5*a_xy.y);
    }`;
  const skyfrag=`
    precision highp float;
    varying vec2 v_uv;
    uniform sampler2D u_day, u_dusk;
    uniform vec4 u_cam;
    uniform vec2 u_shift;
    void main() {
      float night=u_cam.x;
      float aspect=u_cam.y;
      float tall=u_cam.z;
      float wide=u_cam.w;
      vec2 uv=v_uv;
      uv.x += (uv.x-.5)*(.035*wide-.07*tall)*(1.-abs(2.*uv.x-1.));
      uv.y += tall*.087*sin(uv.y*3.1415926);
      uv=uv*.99+.005+u_shift;
      vec3 sky;
      if(night==0.) sky=texture2D(u_day,uv).rgb;
      else if(night==1.) sky=texture2D(u_dusk,uv).rgb;
      else sky=mix(texture2D(u_day,uv).rgb,texture2D(u_dusk,uv).rgb,night);
      vec2 p=vec2((v_uv.x-.69+.074*wide)*aspect,v_uv.y-.42-.14*tall);
      float fall=dot(p,p*vec2(.68,.89));
      float glow=1./(1.+6.2*fall);
      sky+=vec3(.085,.077,.14)*glow*night;
      float dx=abs(v_uv.x-.5);
      sky-=vec3(.049,.033,.041)*night*(dx*dx*2.2);
      // Sub-LSB grain keeps slow colour ramps clean on 8-bit displays.
      float d=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
      sky+=(d-.5)*(.005+.004*night);
      gl_FragColor=vec4(sky,1.);
    }`;
  const vert=`
    precision highp float;
    attribute vec2 a_xy,a_uv,a_mix;
    attribute vec4 a_col;
    uniform vec2 u_dim;
    varying vec2 v_uv,v_mix;
    varying vec4 v_col;
    void main(){
      gl_Position=vec4(a_xy*u_dim+vec2(-1.,1.),0.,1.);
      v_uv=a_uv; v_mix=a_mix; v_col=a_col;
    }`;
  const frag=`
    precision highp float;
    varying vec2 v_uv,v_mix;
    varying vec4 v_col;
    uniform sampler2D u_props;
    void main(){
      vec4 c;
      if(v_mix.y<=-8.){
        float f=max(0.,1.-dot(v_uv,v_uv));
        float t=f*f;
        c=vec4(t*(.28+.72*t*t));
      }else{
        c=texture2D(u_props,v_uv,v_mix.y);
      }
      gl_FragColor=vec4(c.rgb*v_col.rgb,c.a*(1.-v_mix.x))*v_col.a;
    }`;
  const neutral=[1,1,1],pearl=[1,.916,.942],lilac=[.893,.835,1],ice=[.786,.9,1];
  class Batches {
    constructor(g){
      this.gl=g;
      this.data=new Float32Array(40*9300);
      const indices=new Uint16Array(6*9300);
      for(let i=0;i<9300;i++){
        const k=4*i;
        indices.set([k,k+1,k+2,k+2,k+1,k+3],6*i);
      }
      this.vbo=P.buffer(g,g.ARRAY_BUFFER,this.data,g.DYNAMIC_DRAW);
      this.ibo=P.buffer(g,g.ELEMENT_ARRAY_BUFFER,indices);
      this.material=P.makeProgram(g,vert,frag,['a_xy','a_uv','a_col','a_mix'],['u_dim','u_props']);
      this.i=0;
    }
    begin(w){
      this.i=0;
      this.w=w;
    }
    vertex(x,y,u,v,r,g,b,o,l,k){
      const a=this.data,i=this.i;
      a[i]=x;a[i+1]=y;a[i+2]=u;a[i+3]=v;
      a[i+4]=r;a[i+5]=g;a[i+6]=b;a[i+7]=o;
      a[i+8]=l;a[i+9]=k;
      this.i=i+10;
    }
    // One quad, with asymmetric hinges used for the two wings.
    sprite(id,x,y,width,height,angle,alpha,ink=neutral,glow=0,bias=0,pivot=0,slant=0,fold=0){
      if(alpha<.001) return;
      const [u,v,du,dv]=PRISM_PROPS[id];
      const c=cos(angle),s=sin(angle);
      let left=-width/2,right=width/2,top=-height/2,bottom=height/2;
      let u0=u,u1=u+du;
      if(pivot) {
        top=-height*.576;
        bottom=height*.424;
        if(pivot<0){right=0;u1=u+.5*du;}
        else {left=0; u0=u+.5*du;}
      }
      const v0=v,v1=v+dv;
      const [r,g,b]=ink;
      const e=top+slant,f=bottom+slant,h=top+fold,j=bottom+fold;
      this.vertex(x+c*left-s*e,y+s*left+c*e,u0,v0,r,g,b,alpha,glow,bias);
      this.vertex(x+c*right-s*h,y+s*right+c*h,u1,v0,r,g,b,alpha,glow,bias);
      this.vertex(x+c*left-s*f,y+s*left+c*f,u0,v1,r,g,b,alpha,glow,bias);
      this.vertex(x+c*right-s*j,y+s*right+c*j,u1,v1,r,g,b,alpha,glow,bias);
    }
    mote(x,y,r,col,opacity,glow=.5){
      if(opacity<.005 || x<-r || x>this.w+r || y<-r || y>1080+r) return;
      const [a,b,c]=col;
      this.vertex(x-r,y-r,-1,-1,a,b,c,opacity,glow,-10);
      this.vertex(x+r,y-r,1,-1,a,b,c,opacity,glow,-10);
      this.vertex(x-r,y+r,-1,1,a,b,c,opacity,glow,-10);
      this.vertex(x+r,y+r,1,1,a,b,c,opacity,glow,-10);
    }
    paint(tex){
      const g=this.gl,m=this.material;
      if(this.i>this.data.length) throw Error('背景图元过多');
      g.enable(g.BLEND);
      g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
      g.useProgram(m.program);
      g.activeTexture(g.TEXTURE0);
      g.bindTexture(g.TEXTURE_2D,tex);
      g.uniform1i(m.u_props,0);
      g.uniform2f(m.u_dim,2/this.w,-2/1080);
      g.bindBuffer(g.ARRAY_BUFFER,this.vbo);
      g.bufferSubData(g.ARRAY_BUFFER,0,this.data.subarray(0,this.i));
      for(let j=0;j<4;j++){
        g.enableVertexAttribArray(j);
        g.vertexAttribPointer(j,j===2?4:2,g.FLOAT,false,40,[0,8,16,32][j]);
      }
      g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,this.ibo);
      g.drawElements(g.TRIANGLES,this.i*6/40,g.UNSIGNED_SHORT,0);
      g.disableVertexAttribArray(2);
      g.disableVertexAttribArray(3);
    }
  }
  // Cubic Hermite segments interpolate the ribbon's centre and signed
  // half-width. A sign change turns the silk over without changing depth.
  function interpolate(knots,u,field){
    let n=0;
    while(n+2<knots.length && u>knots[n+1][0]) n++;
    const p=knots[max(0,n-1)],a=knots[n],b=knots[n+1],q=knots[min(knots.length-1,n+2)];
    const h=b[0]-a[0],t=sat((u-a[0])/h),s=1-t;
    return (1+2*t)*s*s*a[field]+(1+2*s)*t*t*b[field]+
      t*s*s*h*(b[field]-p[field])/(b[0]-p[0])-t*t*s*h*(q[field]-a[field])/(q[0]-a[0]);
  }
  function band(b,nodes,t,amount,night,index,alpha,depth,soft){
    const w=b.w, count=Math.ceil(w/8)+15;
    const [u,v,du,dv]=PRISM_PROPS.Satin;
    let last=null;
    for(let j=0;j<=count;j++){
      const f=j/count,l=f*1.06-.03,x=w*l;
      const a=x*.004+t*.57+index*1.518;
      const y=interpolate(nodes,l,1)+amount*(9.6*sin(a)+6.72*sin(t*.841-x*.0021+index));
      const h=interpolate(nodes,l,2)*(1+amount*.064*cos(a*1.4))+amount*3.75*sin(a*.84);
      const light=.5+.5*cos(x*.00357+.99*index-t*.224);
      const reflect=max(0,.5+.5*sin(a*.68))**7;
      const k=.898-.155*light+.185*reflect;
      const r=k*(.913+.528*night)+night*reflect*.26;
      const g=k*(1.05+.414*night)+night*light*.136;
      const blue=k*(.934+.857*night)+night*light*.144;
      const opacity=alpha*(.996-.075*light)*min(1,abs(h)*.27+.23);
      const bias=soft+min(.92,abs(h)*.0047);
      let s=u+du*(.007+.986*f);
      const row=[x,y-h,y+h,r,g,blue,opacity,s,bias];
      if(last){
        let q=last;
        const k=night*.059;
        b.vertex(q[0],q[1],q[7],v,q[3],q[4],q[5],q[6],k,q[8]);
        b.vertex(x,y-h,s,v,r,g,blue,opacity,k,bias);
        b.vertex(q[0],q[2],q[7],v+dv,q[3]*depth,q[4]*depth,q[5],q[6],k,q[8]);
        b.vertex(x,y+h,s,v+dv,r*depth,g*depth,blue,opacity,k,bias);
      }
      last=row;
    }
  }
  class Scene {
    constructor(gl) {
      this.gl=gl;
      this.target=null;
      this.mat=P.makeProgram(gl,xyvert,skyfrag,['a_xy'],['u_cam','u_shift','u_day','u_dusk']);
      this.buf=P.buffer(gl,gl.ARRAY_BUFFER,new Float32Array([-1,1,1,1,-1,-1,1,-1]));
      this.b=new Batches(gl);
      const rnd=P.rng(0x7f5b52e);
      this.seeds=Array.from({length:2800},()=>[rnd(),rnd(),rnd(),rnd(),rnd(),rnd(),rnd()]);
    }
    async decode(name,id) {
      const g=this.gl;
      const im=await P.loadImage('art/'+name+'.js',id);
      if(g.isContextLost()) throw Error('WebGL 暂时中断');
      g.activeTexture(g.TEXTURE0);
      const tex=P.makeTexture(g,im,id===12);
      if(id===12 && g.TEXTURE_MAX_LEVEL)g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAX_LEVEL,4);
      im.removeAttribute('src');
      return tex;
    }
    async loadProps(size){
      const tex=await this.decode('props'+size,12);
      if(this.props) this.gl.deleteTexture(this.props);
      this.props=tex;
      this.size=size;
    }
    async load() {
      [this.day,this.night]=await Promise.all([this.decode('MorningSky',10),this.decode('StarSky',11)]);
    }
    // Only the distant planes use this pass in Auto at very high resolutions.
    // The figure, the eye mask, nearby crystals and insects stay full-size.
    distantPass(){
      const g=this.gl;
      const w=g.drawingBufferWidth,h=g.drawingBufferHeight;
      const use=g.blitFramebuffer && P.options.quality==='auto' && w*h>12582912;
      if(this.target && (!use||this.target.width!==w||this.target.height!==h)){
        g.deleteFramebuffer(this.target.fb);
        g.deleteTexture(this.target.tex);
        this.target=null;
      }
      if(!use)return false;
      if(!this.target) {
        const maxSize=g.getParameter(g.MAX_TEXTURE_SIZE);
        const factor=min(sqrt(4096*2304/(w*h)),maxSize/max(w,h));
        const pw=Math.round(w*factor),ph=Math.round(h*factor);
        const fb=g.createFramebuffer(), tex=P.makeTexture(g,null,false);
        g.texImage2D(g.TEXTURE_2D,0,g.RGBA,pw,ph,0,g.RGBA,g.UNSIGNED_BYTE,null);
        g.bindFramebuffer(g.FRAMEBUFFER,fb);
        g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tex,0);
        const ok=g.checkFramebufferStatus(g.FRAMEBUFFER)===g.FRAMEBUFFER_COMPLETE;
        this.target={width:w,height:h,pw,ph,tex,fb,ok};
        if(!ok)g.bindFramebuffer(g.FRAMEBUFFER,null);
      }
      if(this.target.ok){
        g.bindFramebuffer(g.FRAMEBUFFER,this.target.fb);
        g.viewport(0,0,this.target.pw,this.target.ph);
      }
      return this.target.ok;
    }
    copyDistant(){
      const g=this.gl,t=this.target;
      g.bindFramebuffer(g.DRAW_FRAMEBUFFER,null);
      g.blitFramebuffer(0,0,t.pw,t.ph,0,0,t.width,t.height,g.COLOR_BUFFER_BIT,g.LINEAR);
      g.bindFramebuffer(g.FRAMEBUFFER,null);
      g.viewport(0,0,t.width,t.height);
    }
    sky(l,m) {
      const g=this.gl,a=this.mat;
      g.disable(g.BLEND);
      g.useProgram(a.program);
      g.bindBuffer(g.ARRAY_BUFFER,this.buf);
      g.enableVertexAttribArray(0);
      g.disableVertexAttribArray(1);
      g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
      g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,this.day);
      g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,this.night);
      g.uniform1i(a.u_day,0);
      g.uniform1i(a.u_dusk,1);
      g.uniform4f(a.u_cam,m.night,l.w/1080,l.narrow,l.wide);
      g.uniform2f(a.u_shift,m.pointer[0]*.002,m.pointer[1]*.002);
      g.drawArrays(g.TRIANGLE_STRIP,0,4);
      g.activeTexture(g.TEXTURE0);
    }
    stars(l,m) {
      const b=this.b,n=m.night,t=m.t*m.power;
      const count=min(2550,Math.floor(l.w*.38));
      if(n>.001){
        for(let i=0;i<count;i++){
          const [X,Y,r,j,o,f,a]=this.seeds[i];
          const x=X*l.w+2.8*m.pointer[0]*o;
          const y=Y*1080;
          const radius=1.44+pow(r,5)*3.27;
          const twinkle=.79+.18*sin(o*43+t*(.518+.738*j))+.056*cos(t*2.15+a*15);
          const lum=(.296+j*.64)*(.5+.5*r)*n*twinkle*(1-.48*Y);
          const color=f>.78?pearl:(f>.43?lilac:ice);
          b.mote(x,y,radius,color,lum,.77);
          if(r>.955){
            b.mote(x,y,radius*6.7,color,lum*.22,.8);
            if(r>.982) b.sprite('Flash',x,y,23+29*a,35+26*a,.7*f,lum*.76,color,.55);
          }
        }
      }
    }
    clouds(l,m){
      const t=m.drift,n=m.night,b=this.b,k=m.power;
      const {w,narrow:h,wide:u}=l;
      const tint=[1-.41*n,1-.53*n,1-.27*n];
      const clouds=[
        ['Feather',.061,449,612,-21,.89],['Mist',.176,559,627,-3,.82],
        ['Mist',.379,665,959,-7,.516],['Mist',.683,513,842,-16,.43],
        ['Feather',.846,102,790,-12,.81],['Mist',.958,63,598,-11,.79],
        ['Feather',.357,226,935,3,.41],['Feather',.79,680,748,5,.67],
        ['Feather',.511,414,892,-13,.42*u],['Mist',.739,727,915,-2,.52*u],
        ['Feather',.198,281,1023,-11,.5*u],['Mist',.357,487,718,-2,.5*h]
      ];
      for(let j=0;j<clouds.length;j++) {
        const [id,sx,sy,sz,angle,opacity]=clouds[j];
        const x=sx*w+k*32*sin(t*.097+j*1.8)+5.44*m.pointer[0];
        const y=sy+15*sin(t*.125+j*6.2)*k+49*h;
        const scale=sz*(1+.32*u-.33*h);
        b.sprite(id,x,y,scale,scale*(id==='Mist'?.451:.376),angle*deg,
          opacity*(1-.783*n),tint,.166*n,.32);
      }
    }
    silk(l,m) {
      const b=this.b,t=m.drift,k=m.power,n=m.night,h=l.narrow,u=l.wide;
      const Y=136*h;
      const a=[
        [-.05,250-56*u+Y,-105+26*u],[.062,278+25*u+Y,-43],
        [.142,264+75*u+Y,3+46*u],[.225,213+38*u+Y,23-17*u],
        [.328,152-2*u+Y,23-54*u],[.45,120+Y+16*u,-2-14*u],
        [.542,136+Y+134*u,-25+51*u],[.67,217+Y+126*u,-37+52*u],
        [.78,271+Y-54*u,-27-16*u],[.864,281+Y-136*u,-54+56*u],
        [.953,279+Y-160*u,-81+119*u],[1.05,291+Y+29*u,-112+184*u]
      ];
      const c=[
        [-.04,589+44*u+Y*.31,73],[.071,712-92*u+Y*.5,31],
        [.122,761-253*u+Y*.5,3],[.256,864-132*u+Y*.43,-22-16*u],
        [.38,915-26*u+Y*.4,-47+42*u],[.55,808+99*u+Y*.57,-29+109*u],
        [.686,715+80*u+Y*.37,1+42*u],[.805,659+9*u+Y*.43,12-26*u],
        [.887,634-69*u+Y*.36,22-44*u],[1.05,710-42*u+Y*.36,119-105*u]
      ];
      band(b,a,t,k,n,0,1,.91,1.01);
      band(b,c,t,k,n,1,.972,.85,1.21);
      if(u>.015)band(b,[[-.05,150,51],[.11,124,-1],[.247,221,-16],[.32,322,3],[.54,219,37],[.69,176,-13],[.82,227,-1],[.97,503,12],[1.05,621,33]],
        t,k,n,2,u*.26,1,.65);
      if(h>.18)band(b,[[-.05,87,31],[.19,136,0],[.65,77,-19],[1.05,143,38]],
        t,k,n,3,.55*h,.97,1.2);
    }
    shards(l,m,front){
      const {w,narrow:h,wide:u}=l,b=this.b,k=m.power,n=m.night,t=m.drift;
      const blue=[1-.475*n,1-.492*n,1-.216*n];
      const rose=[1-.325*n,1-.561*n,1-.21*n];
      const specs=front?[
        ['Iolite',-.008,24,652,29,.87,1],
        ['Ice',.069,-68,564,112,.53,0],
        ['Needle',.028,225,603,55,.68,0],
        ['Needle',.033,547,552,-61,.51,1],
        ['Iolite',1.014,1026,694,71,.69,0],
        ['Ice',.938,886,398,45,.72*u,1],
        ['Needle',.103,1091,624,-71,.61*u,1],
        ['Iolite',.134,8,386,59,.64*u,0],
        ['Needle',.257,-23,473,31,.41*u,0]
      ]:[
        ['Ice',.012,88,670,-14,.51,1],
        ['Ice',.062,433,661,-23,.32,1],
        ['Ice',.959,637,722,-24,.81,0],
        ['Iolite',.876,925,437,18,.47,1],
        ['Needle',.818,927,411,-15,.37,0],
        ['Ice',.89,78,634,44,.36,1],
        ['Needle',.794,463,514,62,.62*u,1],
        ['Iolite',.099,719,613,-36,.3*u,1],
        ['Ice',.232,151,569,42,.53*u,0],
        ['Needle',.063,703,555,-45,.47*u,1],
        ['Iolite',.772,55,427,31,.48*u,0],
        ['Needle',.849,174,719,49,.35*u,1],
        ['Iolite',.88,147,354,39,.66*h,0],
        ['Ice',.277,421,514,62,.48*h,0]
      ];
      for(let i=0;i<specs.length;i++){
        const [id,f,y,scale,a,alpha,c]=specs[i];
        const j=i+(front?4:0);
        const x=f*w+k*8*sin(t*.243+j*3.44)+m.pointer[0]*(front?10:3);
        const yy=y+11*k*cos(t*.276+j*3.817)+m.pointer[1]*(front?8:3);
        const height=scale*(1-.49*h+.063*u);
        b.sprite(id,x,yy,height*.511,height,a*deg+.021*k*cos(t*.26+j),alpha,c?rose:blue,n*.149,front?.69:1.82);
      }
    }
    insects(l,m,front) {
      if(!m.options.butterflies) return;
      const {w,s,fx,fy,wide:u,narrow:h}=l,t=m.drift,k=m.power,n=m.night,b=this.b;
      const rest=1-.3*h;
      const blue=[1-.203*n,1-.179*n,1], pale=[1-.12*n,1-.18*n,1];
      const main=front?[
        ['MauveWing',fx-263*s,fy+112*s,92*s,32,.99,0,1,0],
        ['RoseWing',min(w-56,fx+365*s),fy-81*s,83*s,-14,.97,1,1,1],
        ['BlueWing',.171*w,438+123*h,65*rest,-23,.94,0,.88,2],
        ['BlueWing',fx-708*s,fy+453*s,51*s,28,.94,1,.81,3],
        ['MauveWing',.213*w,528+56*h,29*rest,14,.86,0,.92,4],
        ['RoseWing',.358*w,358+72*h,35*rest,22,.7,1,.76,5],
        ['BlueWing',.117*w,803+39*h,29*rest,-12,.96,0,.8,6],
        ['MauveWing',fx+356*s,fy+489*s,31*s,27,.89,1,.68,7],
        ['RoseWing',.821*w,477,89,u*.95+22,u*.95,1,.87,8],
        ['BlueWing',.77*w,559,55,-31,u*.82,1,.66,9],
        ['MauveWing',.25*w,253,66,41,u*.95,0,.75,10],
        ['RoseWing',.52*w,213,65,21,h*.87,1,.81,11]
      ]:[
        ['RoseWing',fx-148*s,fy-266*s,84*s,-77,.98,1,.72,14],
        ['MauveWing',fx-346*s,fy-186*s,62*s,33,.97,0,.95,15],
        ['MauveWing',fx-346*s,fy-120*s,26*s,-21,.85,0,.71,16],
        ['MauveWing',fx-387*s,fy+324*s,34*s,47,.94,0,.79,17],
        ['BlueWing',.282*w,616+112*h,33*rest,28,.74,0,.66,18],
        ['MauveWing',.08*w,297,37,31,.48*u,0,.83,19],
        ['RoseWing',.893*w,392,39,-28,.98*u,1,.67,20],
        ['BlueWing',.326*w,549,37,-12,.96*u,0,.68,21],
        ['RoseWing',.625*w,285,28,23,.87*h,1,.86,22]
      ];
      for(const [name,x0,y0,dim,ang,alpha,warm,amp,i] of main){
        if(alpha<.01)continue;
        const phase=1.847*i;
        const x=x0+k*(amp*18*cos(t*.684+phase)+6*sin(t*1.283+2*phase))+m.pointer[0]*4.1;
        const y=y0+k*(amp*11*sin(t*.794+phase*.827)+5*sin(t*1.787-phase))+m.pointer[1]*4.1;
        const rot=ang*deg+k*.19*sin(t*.829+phase);
        const beat=t*(2.71+.69*cos(phase))+phase+.73*sin(t*1.88-phase);
        const wave=pow(.5+.5*sin(beat),1.36)*min(k,1.11);
        const wing=dim*(1.04-.36*wave);
        const height=dim*(.824+.05*sin(beat-.1));
        const curl=dim*(.144*wave+.058*cos(beat));
        const shade=warm?pale:blue;
        const shadow=1-.14*wave;
        b.sprite(name,x,y,wing*(.85+.13*cos(phase)),height,rot,alpha,shade,n*.16,.08,-1,-curl,0);
        b.sprite(name,x,y,wing*(.86-.13*cos(phase)),height,rot,alpha,
          [shade[0]*shadow,shade[1]*shadow,shade[2]*shadow],n*.16,.08,1,0,-curl*.76);
      }
    }
    gems(l,m,front) {
      const {fx,fy,s,w,narrow:h,wide:u}=l,k=m.power,t=m.drift,n=m.night,b=this.b;
      const blue=[1-.238*n,1-.256*n,1-.059*n];
      const rose=[1-.128*n,1-.344*n,1-.116*n];
      const scale=1-.37*h;
      if(!front) {
        const x=min(w-52,fx+465*s)+7*k*sin(t*.418-.9);
        const y=fy-7*s+9*k*cos(t*.583);
        b.sprite('DuskGem',x,y,159*s,159*s,.099+.079*k*sin(t*.41),.968,blue,.066,.02);
        b.sprite('Firefly',x+39*s,y+42*s,67*s,67*s,.64,.87,pearl,.3);
        if(u>.01) {
          const r=.76+.24*u;
          const x=w*.893-29*k*cos(t*.219),y=706+19*k*sin(t*.324);
          b.sprite('SunGem',x,y,216*r,216*r,-.14+.16*k*sin(t*.314),.826*u,rose,.07,.65);
          b.sprite('DuskGem',.306*w,146+8*k*cos(t*.367),76*r,76*r,.258,.81*u,blue,.1,.74);
        }
        if(h>.03) b.sprite('DuskGem',w*.62,159+12*k*sin(t*.377),121,121,.23,.86*h,blue,.12,.53);
      } else {
        const x=.145*w+12*k*sin(t*.286+.53)-m.pointer[0]*5;
        const y=855+25*h+12*k*sin(t*.54)+m.pointer[1]*5;
        const sz=225*scale;
        b.sprite('SunGem',x,y,sz,sz,-.094+.076*k*sin(t*.328),.986,rose,.053);
        b.sprite('Firefly',x-49*scale,y-54*scale,111*scale,94*scale,.63,.52+.223*k*sin(t*1.556),pearl,.278);
        const rx=mix(w*.844,fx+415*s,u*.55)+17*k*sin(t*.237)+m.pointer[0]*9;
        const ry=1059+k*13*cos(t*.278)-m.pointer[1]*8;
        const rz=(531+62*u)*scale;
        b.sprite('ForegroundGem',rx,ry,rz,rz,.113+.064*k*sin(t*.25),.746,blue,.036,1.79);
        b.sprite('Firefly',rx-31*scale,ry-188*scale,159*scale,146*scale,.725,.76,neutral,.517);
        b.sprite('Firefly',rx+41*scale,ry-181*scale,115*scale,107*scale,.613,.87,lilac,.359);
      }
    }
    specks(l,m,front){
      if(!m.options.ambience) return;
      const w=l.w,n=m.night,t=m.drift,b=this.b;
      const count=min(420,Math.floor(w*(front?.031:.079)));
      for(let i=0;i<count;i++){
        const [a,z,r,u,v,f,j]=this.seeds[1300+i+(front?611:0)];
        const x=a*(w+120)-60+sin(t*.33+f*21)*19+.19*min(w,450)*m.pointer[0]*(front?.16:.09);
        const y=((z*1330-((t*(front?9:4)*(r+.61))%1330)+1330)%1330)-122;
        const dist=Math.hypot(l.fx-x,l.fy-y);
        const col=j>.57?ice:(j>.28?pearl:lilac);
        const alpha=(.41+.41*f+.155*sin(t*.95+u*24))*(.58+.221*n)*(front?ease((dist-l.s*94)/(l.s*96)):1);
        if(r>.891 && !front){
          b.sprite('Flake',x,y,14*v+4,26*v+6,t*.351+u*12,.809*alpha,col,.25);
        } else if(r>.917 && front) {
          b.sprite('Flash',x,y,29+v*15,44+v*21,.34+u*.9,.86*alpha,col,.41);
        } else {
          const d=(front?6.3:3.8)*(.291+v*1.74);
          b.mote(x,y,d,col,alpha*(front?.68:.85),.14);
          if(i%6===0)b.mote(x,y,d*3,col,alpha*.27,.32);
        }
      }
    }
    background(l,m) {
      const down=this.distantPass();
      this.sky(l,m);
      this.b.begin(l.w);
      if(m.options.ambience)this.stars(l,m);
      this.clouds(l,m);
      this.shards(l,m,false);
      this.silk(l,m);
      this.specks(l,m,false);
      this.gems(l,m,false);
      this.insects(l,m,false);
      this.b.paint(this.props);
      if(down)this.copyDistant();
    }
    foreground(l,m,anchors) {
      const {s,x,y}=l,t=m.drift,n=m.night,k=m.power,b=this.b;
      this.b.begin(l.w);
      this.shards(l,m,true);
      this.gems(l,m,true);
      this.insects(l,m,true);
      this.specks(l,m,true);
      if(m.options.ambience){
        const fire=(a,c,w,h,angle,alpha,color=neutral)=>{
          b.sprite('Firefly',x+a*s,y+c*s,w*s,h*s,angle,alpha,color,.204);
        };
        const phase=.719+.136*k*sin(t*1.272+.71)+.088*k*cos(t*2.735);
        fire(1568,842,498,514,.732,phase-.09,lilac);
        fire(1568,842,293,333,.732,phase-.134);
        fire(1452,994,246,268,.691,.66+.21*k*cos(t*1.617),pearl);
        fire(1400,780,81,79,.57,.64+.174*k*sin(t*1.392),pearl);
        const g=anchors.gem;
        if(g) {
          fire(g.x,g.y,119+61*m.fx,139+93*m.fx,.68,.22+.119*k*cos(t*2.14)+.3*m.fx);
          b.mote(x+s*g.x,y+s*g.y,94*s,pearl,.091+.062*n+.21*m.fx,.43);
        }
      }
      b.paint(this.props);
    }
  }
  P.Scene=Scene;
})(window.Prism);
