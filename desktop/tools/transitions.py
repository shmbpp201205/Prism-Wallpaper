"""Sample click changes, minimum/maximum motion settings and rig contacts."""
from view import *
def samples():
    with browser(3840,2160,hardware=True) as pg:
        x,y=[round(a) for a in status(pg)['face']]
        faces=[]
        for pose in (2,4,5):
            pg.evaluate('''p=>{
              const m=Prism.motion;
              m.change(0,true);m.change(p);m.gaze=[0,0,-100];
            }''',pose)
            for delta in [0,.09,.112,.161,.493]:
                pg.evaluate('t=>Prism.test.step(t)',delta)
                faces.append(snap(pg,[x-187,y-144,374,308]))
        sheet(faces,5).resize((1496,739),Image.Resampling.LANCZOS).save(out/'switches.png')
        pg.evaluate('Prism.motion.change(0,true);Prism.set({strength:150})')
        hands=[]
        for t in [.18,.94,1,1.1,1.41,2.68]:
            pg.evaluate('t=>Prism.test.step(t)',t)
            hands.append(snap(pg,[x-282,y+49,487,441]))
        sheet(hands,3).resize((1134,685),Image.Resampling.LANCZOS).save(out/'grip_motion.png')
        res=pg.evaluate('''()=>{
          const m=Prism.motion,p=Prism.portrait,model=p.model,d=model.drawables;
          const samples=1800,maxMove={},spread={},separation={},extents={};
          const group=['PalmL','PalmR','ThumbR','Glass','CuffR','CuffL','InnerFire'];
          m.change(0,true); m.apply(m.base); p.update();
          const base=d.vertexPositions.map(v=>v.slice());
          let minL=1,minR=1,blinks=0,last=false,worst=0,signals=0,folds={};
          for(let k=0;k<samples;k++){
            if(k%83===0) m.track((k%166===0?1:-1)*589,(k%249===0?1:-1)*360);
            if(k>750 && k%67===0) m.react();
            m.update(1/30);p.update();
            const vl=m.p.values[m.params.indexOf('EyeLOpen')],vr=m.p.values[m.params.indexOf('EyeROpen')];
            minL=Math.min(minL,vl);minR=Math.min(minR,vr);
            if(!last && vl<.06 && vr<.06)blinks++;
            last=vl<.06&&vr<.06;
            const pairs=group.map(n=>d.ids.indexOf(n));
            const grip=pairs.map(j=>[(d.vertexPositions[j][0]-base[j][0])*600,(d.vertexPositions[j][1]-base[j][1])*600]);
            for(const q of grip)worst=Math.max(worst,Math.abs(q[0]-grip[0][0]),Math.abs(q[1]-grip[0][1]));
            for(let j=0;j<d.count;j++){
              const id=d.ids[j],v=d.vertexPositions[j],old=base[j],idx=d.indices[j];
              const box=extents[id]||(extents[id]=[1e6,1e6,-1e6,-1e6]);
              let peak=maxMove[id]||0;
              for(let a=0;a<v.length;a+=2){
                const x=1024+v[a]*600,y=490-v[a+1]*600;
                box[0]=Math.min(box[0],x);box[1]=Math.min(box[1],y);
                box[2]=Math.max(box[2],x);box[3]=Math.max(box[3],y);
                const dx=v[a]-old[a],dy=v[a+1]-old[a+1];
                peak=Math.max(peak,600*Math.sqrt(dx*dx+dy*dy));
              }
              maxMove[id]=peak;
              if(d.opacities[j]<.08) continue;
              let flipped=0;
              for(let a=0;a<idx.length;a+=3){
                const n=2*idx[a],b=2*idx[a+1],c=2*idx[a+2];
                const area=(v[b]-v[n])*(v[c+1]-v[n+1])-(v[b+1]-v[n+1])*(v[c]-v[n]);
                if(!Number.isFinite(area))throw Error(id+' invalid');
                if(area<0)flipped++;
              }
              if(flipped)folds[id]=Math.max(flipped,folds[id]||0);
            }
          }
          return {samples,worst,blinks,minL,minR,peak:maxMove,extents,folds};
        }''')
        print('Blink count',res['blinks'],'worst grip drift',res['worst'],'flipped triangles',res['folds'],flush=True)
        assert res['worst']<.005 and res['blinks']>=6
        assert status(pg)['err']==0
        (out/'simulation.json').write_text(json.dumps(res,indent=1))
if __name__=='__main__':samples()
