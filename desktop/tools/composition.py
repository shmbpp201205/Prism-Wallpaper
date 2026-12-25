"""Lay the Photoshop sky elements out on the 8192 x 4800 editable artboard.
Only the props are rendered here. The 71 original character layers, clipping
masks and editable light layer stay live in the Photoshop composition."""
from view import *
from masters import character
from psd_tools import PSDImage

dest=root/'work/composition'
dest.mkdir(parents=True,exist_ok=True)
back=['Clouds','Quartz','Silk','Orbit','FarFlight']
front=['Frame','NearGlass','Flight','Light']
def create():
    layers={}
    with browser(1024,600,hardware=True) as pg:
        pg.evaluate('''()=>{
          const {scene:s,gl:g,portrait:p,motion:m}=Prism;
          const l={w:1843.2,s:.9,x:0,y:99,fx:1251,fy:369,wide:0,narrow:0};
          const tile=document.createElement("canvas");
          tile.width=2048;tile.height=1200;
          const ctx=tile.getContext("2d");
          const fb=g.createFramebuffer(),tex=Prism.makeTexture(g,null,false);
          g.texImage2D(g.TEXTURE_2D,0,g.RGBA,2048,1200,0,g.RGBA,g.UNSIGNED_BYTE,null);
          g.bindFramebuffer(g.FRAMEBUFFER,fb);
          g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tex,0);
          g.clearColor(0,0,0,0);
          m.change(0,true);m.apply(m.base);m.fx=0;p.update();
          const methods={
             Clouds:()=>{s.stars(l,m);s.clouds(l,m)},
             Quartz:()=>s.shards(l,m,false),
             Silk:()=>s.silk(l,m),
             Orbit:()=>{s.specks(l,m,false);s.gems(l,m,false)},
             FarFlight:()=>s.insects(l,m,false),
             Frame:()=>s.shards(l,m,true),
             NearGlass:()=>s.gems(l,m,true),
             Flight:()=>s.insects(l,m,true),
             Light:()=>{
               s.specks(l,m,true);
               const orig=[s.shards,s.gems,s.insects,s.specks,s.b.paint,s.b.begin];
               s.shards=s.gems=s.insects=s.specks=s.b.paint=s.b.begin=()=>{};
               s.foreground(l,m,p.anchors);
               [s.shards,s.gems,s.insects,s.specks,s.b.paint,s.b.begin]=orig;
             }
          };
          const data=new Uint8Array(2048*1200*4),buf=ctx.createImageData(2048,1200);
          window.psdTile=([key,night,i,j])=>{
            m.night=night;
            g.bindFramebuffer(g.FRAMEBUFFER,fb);
            g.viewport(-2048*i,-1200*(3-j),8192,4800);
            g.clear(g.COLOR_BUFFER_BIT);
            s.b.begin(l.w);
            methods[key]();
            s.b.paint(s.props);
            g.readPixels(0,0,2048,1200,g.RGBA,g.UNSIGNED_BYTE,data);
            if(g.getError()) throw Error('WebGL layer capture');
            let used=false;
            const out=buf.data;
            for(let y=0;y<1200;y++){
              for(let x=0,src=8192*(1199-y),to=8192*y;x<2048;x++,src+=4,to+=4){
                const alpha=Math.max(data[src+3],data[src],data[src+1],data[src+2]);
                if(!alpha){out[to+3]=0;continue;}
                const f=255/alpha;
                used=true;
                out[to]=f*data[src];out[to+1]=f*data[src+1];out[to+2]=f*data[src+2];out[to+3]=alpha;
              }
            }
            if(!used)return "";
            ctx.putImageData(buf,0,0);
            return tile.toDataURL('image/png').split(',')[1];
          };
        }''')
        for night in (0,1):
            for key in back+front:
                name=['Day','Night'][night]+key
                sheet=Image.new('RGBA',(8192,4800))
                for j in range(4):
                    for i in range(4):
                        data=pg.evaluate('window.psdTile',[key,night,i,j])
                        if data:sheet.paste(Image.open(io.BytesIO(base64.b64decode(data))),(i*2048,j*1200))
                box=sheet.getbbox()
                assert box is not None
                layers[name]=box
                sheet.crop(box).save(dest/(name+'.png'),compress_level=3)
                sheet.thumbnail((1024,600))
                sheet.save(dest/(name+'_thumb.png'))
                del sheet
                print(name,box,flush=True)
    (dest/'layout.json').write_text(json.dumps(layers,indent=1))
def job():
    data=json.loads((dest/'layout.json').read_text())
    item=character()
    items=[]
    def insert(name,group):
        left,top,_,_=data[name]
        items.append(dict(id=name,file='work/composition/'+name+'.png',left=left,top=top,group=group))
    for prefix,sky in [('Day','MorningSky'),('Night','StarSky')]:
        grp=prefix+' · Sky'
        items.append(dict(id=sky,file='art/painted/'+sky+'.png',left=0,top=0,group=grp))
        for n in back:insert(prefix+n,grp)
    for row in item['items']:
        row.update(file='art/painted/'+row['id']+'.png',character=True)
        items.append(row)
    for prefix in ['Day','Night']:
        for n in front:insert(prefix+n,prefix+' · Light')
    item.update(items=items,name='Prism • Composition',title='Prism_Composition')
    (root/'work/ps/Prism_Composition.jsxinc').write_text('('+json.dumps(item,ensure_ascii=True)+');',encoding='utf8')
    print(len(items),'painted layers and 1 light filter')
    return item
def check(items):
    doc=PSDImage.open(root/'art/PSD/Prism_Composition.psd')
    ls={p.name:p for p in doc.descendants() if not p.is_group()}
    assert len(ls)==len(items)+1,len(ls)
    for r in items:
        layer=ls[r['id']]
        assert layer.visible==r.get('visible',True),layer.name
        assert bool(layer.clipping)==r.get('clipped',False),layer.name
        x,y,_,_=Image.open(r['file']).getbbox()
        assert abs(layer.left-r['left']-x)<3 and abs(layer.top-r['top']-y)<3,layer.name
    print(doc,'pixel layers',len(ls),'top levels',[(p.name,p.visible) for p in doc])
    assert len(ls)==92
if __name__=='__main__':
    if 'render' in sys.argv:create()
    item=job()
    if 'check' in sys.argv:check(item['items'])
