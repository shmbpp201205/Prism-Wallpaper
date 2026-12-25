/* Prism · Cubism Core model and the WebGL renderer for this particular rig */
(function (P) {
  'use strict';
  const {ox, oy, scale} = PRISM_MODEL;
  const clipRect = [1248, 184, 294, 214];
  const textureWaiters = new Map();
  function readScript(url) {
    return new Promise((resolve,reject) => {
      const s = document.createElement('script');
      s.onload = () => { s.remove(); resolve(); };
      s.onerror = () => { s.remove(); reject(new Error('缺少文件 '+url)); };
      s.src = url;
      document.head.appendChild(s);
    });
  }
  window.PrismTexture = function(index, src) {
    const waiter = textureWaiters.get(index);
    if (!waiter) return;
    textureWaiters.delete(index);
    const img = new Image();
    img.onload = () => waiter.resolve(img);
    img.onerror = () => waiter.reject(new Error('纹理解码失败 '+index));
    img.src = src;
  };
  function loadImage(url, index) {
    return new Promise((resolve,reject) => {
      textureWaiters.set(index,{resolve,reject});
      readScript(url).catch(e => {
        textureWaiters.delete(index);
        reject(e);
      });
    });
  }
  function makeProgram(gl,vertex,fragment,attribs,uniforms) {
    const program = gl.createProgram();
    function compile(type,source) {
      const s = gl.createShader(type);
      gl.shaderSource(s,source);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
      gl.attachShader(program,s);
      gl.deleteShader(s);
    }
    compile(gl.VERTEX_SHADER,vertex);
    compile(gl.FRAGMENT_SHADER,fragment);
    attribs.forEach((n,i)=>gl.bindAttribLocation(program,i,n));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    let loc={program};
    for (const name of uniforms) loc[name]=gl.getUniformLocation(program,name);
    return loc;
  }
  function makeTexture(gl, image, mips=true) {
    const tex=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,tex);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mips?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    if (image) {
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
      if (mips) gl.generateMipmap(gl.TEXTURE_2D);
    }
    return tex;
  }
  function buffer(gl,target,array,usage) {
    const b=gl.createBuffer();
    gl.bindBuffer(target,b);
    gl.bufferData(target,array,usage||gl.STATIC_DRAW);
    return b;
  }
  async function readMoc() {
    // Local Chromium installations can deny XHR for file://. binary.js contains
    // a byte-identical transport copy so previewing needs no web server.
    if (location.protocol !== 'file:') {
      try {
        const r = await fetch('model/Prism.moc3');
        if (r.ok) {
          const data = await r.arrayBuffer();
          if (new DataView(data).getUint32(0)===0x4d4f4333) return data;
        }
      } catch (_) {}
    }
    await readScript('model/binary.js');
    const bytes=atob(window.PRISM_BYTES), src=new Uint8Array(bytes.length);
    window.PRISM_BYTES=null;
    for(let i=0;i<bytes.length;i++) src[i]=bytes.charCodeAt(i);
    return src.buffer;
  }
  async function openModel() {
    const c=window.Live2DCubismCore;
    if (!c) throw Error('无法加载 Live2D Cubism Core');
    let ready=false;
    const raw=await readMoc();
    for(let i=0;i<400;i++){
      try {ready=!!c.Version.csmGetVersion();} catch(_){}
      if(ready) break;
      await new Promise(r=>setTimeout(r,20));
    }
    if (!ready) throw Error('Cubism Core 初始化超时');
    if(c.Memory.initializeAmountOfMemory) c.Memory.initializeAmountOfMemory(80*1024*1024);
    const moc=c.Moc.fromArrayBuffer(raw);
    if(!moc || !moc.hasMocConsistency(raw)) throw Error('模型数据不完整');
    const model=c.Model.fromMoc(moc);
    if(!model) throw Error('模型初始化失败');
    model.update();
    return {moc,model};
  }
  const vert=`
    precision highp float;
    attribute vec2 a_pos, a_uv;
    varying vec2 v_uv, v_clip;
    uniform vec4 u_map, u_mask;
    void main(){
      vec2 xy = vec2(${ox}.0,${oy}.0) + a_pos * vec2(${scale}.0,-${scale}.0);
      gl_Position=vec4(xy*u_map.xy+u_map.zw,0.,1.);
      v_clip=(xy-u_mask.xy)/u_mask.zw;
      v_uv=vec2(a_uv.x,1.-a_uv.y);
    }`;
  const frag=`
    precision highp float;
    varying vec2 v_uv, v_clip;
    uniform sampler2D u_sheet, u_eyes;
    uniform float u_opacity, u_night;
    uniform bool u_cut;
    void main(){
      vec4 px=texture2D(u_sheet,v_uv);
      if (u_cut) px *= texture2D(u_eyes,v_clip).a;
      // Night light cools the midtones, keeps the eye catchlights warm and
      // leaves a blue-violet reflection on the dark fabrics.
      vec3 cool = px.rgb * vec3(.741,.757,.888) + vec3(.025,.026,.08)*px.a;
      float light=smoothstep(.77,1.02,max(px.r,max(px.g,px.b)));
      cool += vec3(.073,.058,.062)*light;
      gl_FragColor=vec4(mix(px.rgb,cool,u_night),px.a)*u_opacity;
    }`;

  class Portrait {
    constructor(gl,instance) {
      this.gl=gl;
      this.moc=instance.moc;
      this.model=instance.model;
      const d=instance.model.drawables;
      this.material = makeProgram(gl,vert,frag,['a_pos','a_uv'],
        ['u_map','u_mask','u_sheet','u_eyes','u_cut','u_opacity','u_night']);
      this.textures=[];
      this.slots=[];
      this.order=Array.from({length:d.count},(_,i)=>i).sort((a,b)=>d.renderOrders[a]-d.renderOrders[b]);
      const count=d.vertexCounts.reduce((x,y)=>x+y,0);
      const uv=new Float32Array(count*2);
      const indices=new Uint16Array(d.indexCounts.reduce((x,y)=>x+y,0));
      this.positions=new Float32Array(count*2);
      this.masks=[];
      this.face={x:1390,y:300};
      this.anchors={};
      let vertex=0,index=0;
      for (let i=0;i<d.count;i++) {
        uv.set(d.vertexUvs[i],vertex*2);
        const offset=index;
        for(const j of d.indices[i]) indices[index++]=vertex+j;
        this.slots.push({start:vertex*2,index:offset*2,length:d.indexCounts[i],
            tex:d.textureIndices[i],cut:d.maskCounts[i]>0});
        if(d.maskCounts[i] && !this.masks.includes(d.masks[i][0])) this.masks.push(d.masks[i][0]);
        vertex+=d.vertexCounts[i];
      }
      this.pin('face','Porcelain',1390,300);
      this.pin('gem','Glint',1317,421);
      this.posBuffer=buffer(gl,gl.ARRAY_BUFFER,this.positions,gl.DYNAMIC_DRAW);
      this.uvBuffer=buffer(gl,gl.ARRAY_BUFFER,uv);
      this.indexBuffer=buffer(gl,gl.ELEMENT_ARRAY_BUFFER,indices);
      // A full-resolution transparent mask restricted to the eye region avoids
      // both a screen-sized stencil and hard edges on half-closed eyelashes.
      this.maskTex=makeTexture(gl,null,false);
      this.mw=clipRect[2]*4;
      this.mh=clipRect[3]*4;
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,this.mw,this.mh,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
      this.maskFbo=gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER,this.maskFbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.maskTex,0);
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error('眼部蒙版初始化失败');
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    }
    pin(label,id,x,y){
      const d=this.model.drawables;
      const idx=d.ids.indexOf(id);
      if(idx===-1) return;
      const pos=d.vertexPositions[idx];
      let best=Infinity;
      for(let j=0;j<pos.length;j+=2) {
        const dx=x-ox-scale*pos[j],dy=y-oy+scale*pos[j+1],r=dx*dx+dy*dy;
        if(r<best) {
          best=r;
          this.anchors[label]={idx,j,dx,dy,x,y};
        }
      }
    }
    async load(size) {
      const gl=this.gl;
      for(let i=0;i<PRISM_MODEL.textures;i++) {
        const img=await loadImage(`model/atlas${size}_${i}.js`,i);
        if(gl.isContextLost()) throw Error('WebGL 暂时中断');
        gl.activeTexture(gl.TEXTURE0);
        const tex=makeTexture(gl,img);
        if(this.textures[i]) gl.deleteTexture(this.textures[i]);
        this.textures[i]=tex;
        img.removeAttribute('src');
      }
      this.size=size;
    }
    update() {
      this.model.update();
      const d=this.model.drawables;
      for(let i=0;i<d.count;i++) this.positions.set(d.vertexPositions[i],this.slots[i].start);
      for(const n in this.anchors){
        const a=this.anchors[n],v=d.vertexPositions[a.idx];
        a.x=ox+scale*v[a.j]+a.dx;
        a.y=oy-scale*v[a.j+1]+a.dy;
      }
      this.face=this.anchors.face;
    }
    draw(layout,night) {
      const gl=this.gl, m=this.material, d=this.model.drawables;
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(m.program);
      gl.enableVertexAttribArray(0);
      gl.enableVertexAttribArray(1);
      gl.bindBuffer(gl.ARRAY_BUFFER,this.posBuffer);
      gl.bufferSubData(gl.ARRAY_BUFFER,0,this.positions);
      gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
      gl.bindBuffer(gl.ARRAY_BUFFER,this.uvBuffer);
      gl.vertexAttribPointer(1,2,gl.FLOAT,false,0,0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,this.indexBuffer);
      gl.uniform1i(m.u_sheet,0);
      gl.uniform1i(m.u_eyes,1);
      gl.uniform4fv(m.u_mask,clipRect);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D,this.textures[0]);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindFramebuffer(gl.FRAMEBUFFER,this.maskFbo);
      gl.viewport(0,0,this.mw,this.mh);
      gl.clearColor(0,0,0,0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform1f(m.u_night,0);
      const [x,y,w,h]=clipRect;
      gl.uniform4f(m.u_map,2/w,2/h,-1-2*x/w,-1-2*y/h);
      let tex=-1;
      const mesh=(id)=>{
        const a=this.slots[id], op=d.opacities[id];
        if(op<0.001) return;
        if(a.tex!==tex) {
          gl.bindTexture(gl.TEXTURE_2D,this.textures[a.tex]);
          tex=a.tex;
        }
        gl.uniform1i(m.u_cut,a.cut?1:0);
        gl.uniform1f(m.u_opacity,op);
        gl.drawElements(gl.TRIANGLES,a.length,gl.UNSIGNED_SHORT,a.index);
      };
      this.masks.forEach(mesh);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D,this.maskTex);
      gl.activeTexture(gl.TEXTURE0);
      gl.uniform4f(m.u_map,2*layout.s/layout.w,-2*layout.s/1080,2*layout.x/layout.w-1,1-2*layout.y/1080);
      gl.uniform1f(m.u_night,night);
      this.order.forEach(mesh);
    }
  }
  Object.assign(P,{openModel,Portrait,makeProgram,makeTexture,buffer,loadImage});
})(window.Prism=window.Prism||{});
