"""Submit the final layers to Photoshop and inspect the written PSD."""
from plates import *
from psd_tools import PSDImage
ps=root/'work/ps'
def character():
    g=getplates()
    def order(p):
        if 30<=p.z<=33:return 30+(.41 if p.info.get('side')=='L' else 0)+(p.z-30)*.08
        return p.z
    groups=[(1,'01 · Rose train'), (8,'02 · Floating hair'),(13,'03 · Back of dress'), (19,'04 · Bodice and hair base'),
            (21,'05 · Petticoat'), (26,'06 · Face and lap'),(28,'07 · Lips'), (33,'08 · Eyes and clipped irises'),
            (37,'09 · Lids and eyebrows'),(44,'10 · Bangs and pins'),(50,'11 · Cap and silk'),
            (62,'12 · Skirt and waist bow'),(66,'13 · Sleeves and jewel'),(84,'14 · Hands and crystal')]
    out=[]
    for p in sorted(g,key=order):
        name=next(k for t,k in groups if p.z<=t)
        out.append(dict(id=p.id,group=name,left=p.x*4,top=(p.y+110)*4,
                        clipped='mask' in p.info,visible=not p.info.get('hidden',False),
                        opacity={'Glint':65,'InnerFire':74,'CatchlightL':86,'CatchlightR':86}.get(p.id,100)))
    return dict(items=out,width=8192,height=4800,title='Prism_Character',name='Prism Character')
def assets():
    out=[]
    for p in getplates(True):
        out.append(dict(id=p.id,group=p.info.get('category','Overlays'),left=p.info.get('left',0)*4,top=p.info.get('top',0)*4,visible=not p.info.get('hidden',False),clipped=False))
    out.sort(key=lambda r:r['group'])
    return dict(items=out,width=8192,height=4800,title='Prism_Atmosphere',name='Prism Atmosphere')
if __name__=='__main__':
    job=assets() if 'sky' in sys.argv else character()
    if 'check' in sys.argv:
        doc=PSDImage.open('art/PSD/'+job['title']+'.psd')
        print(doc,doc.width,doc.height)
        ls=[p for p in doc.descendants() if not p.is_group()]
        print(len(ls),'pixel layers',len(doc),'groups')
        assert len(ls)==len(job['items'])
        log=[]
        for r in job['items']:
            q=next(x for x in ls if x.name==r['id'])
            x,y,u,v=Image.open('art/painted/'+q.name+'.png').getbbox()
            log.append(dict(layer=q.name,expected=[r['left']+x,r['top']+y],got=[q.left,q.top],clipped=bool(q.clipping),visible=q.visible))
            assert q.visible==r['visible'] and bool(q.clipping)==r['clipped'],log[-1]
            assert max(abs(q.left-r['left']-x),abs(q.top-r['top']-y))<=2,log[-1]
        (root/'work/checks'/(job['title']+'_layers.json')).write_text(json.dumps(log,indent=1))
        print('PSD positions and clipping valid')
    else:
        (ps/(job['title']+'.jsxinc')).write_text('('+json.dumps(job,ensure_ascii=True)+');',encoding='utf8')
        print(job['title'],len(job['items']))
