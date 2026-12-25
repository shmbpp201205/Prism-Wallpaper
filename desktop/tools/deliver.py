"""Package and validate the offline project without using the working tree's
browser cache. The output archive only contains the runtime and user guide."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageChops
import os,re,io,hashlib,base64,json,tempfile,sys,shutil
from livecheck import demo,diagnostics,browser
root=Path(__file__).resolve().parents[1]
os.chdir(root)
project=root/'Prism'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))
def verify(folder):
    proj=folder/'Prism'
    cfg=read(proj/'project.json')
    assert cfg['type']=='web' and (proj/cfg['file']).is_file()
    assert (proj/cfg['preview']).is_file()
    props=cfg['general']['properties']
    assert set(props)=={'theme','gaze','strength','butterflies','ambience','quality'}
    for k,v in props.items():
        assert v['type'] in ['combo','slider','bool']
        if v['type']=='combo':assert v['value'] in {q['value'] for q in v['options']}
    assert [q['value'] for q in props['theme']['options']]==['day','night']
    mdl=proj/'model'
    model=read(mdl/'Prism.model3.json')
    refs=model['FileReferences']
    assert all((mdl/p).is_file() for p in [refs['Moc'],*refs['Textures'],refs['DisplayInfo']])
    assert len(refs['Expressions'])==6
    ids={v['Id'] for v in read(mdl/refs['DisplayInfo'])['Parameters']}
    assert len(ids)==27
    for e in refs['Expressions']:
        a=read(mdl/e['File'])
        assert all(p['Id'] in ids for p in a['Parameters'])
    for m in refs['Motions']['Idle']:
        d=read(mdl/m['File'])
        assert len(d['Curves'])==d['Meta']['CurveCount']
        count=sum((len(p['Segments'])-2)//7 for p in d['Curves'])
        assert count==d['Meta']['TotalSegmentCount']
        assert all(p['Id'] in ids and p['Segments'][-2]==d['Meta']['Duration'] for p in d['Curves'])
    moc=(mdl/refs['Moc']).read_bytes()
    payload=base64.b64decode((mdl/'binary.js').read_bytes().split(b'"')[1],validate=True)
    assert moc==payload and moc.startswith(b'MOC3')
    print('MOC3 packed input identical',len(moc),flush=True)
    for i,relpath in enumerate(refs['Textures']):
        wrapper=(mdl/f'atlas4096_{i}.js').read_bytes()
        webp=base64.b64decode(wrapper.split(b'base64,')[1].split(b'"')[0],validate=True)
        rgba=Image.open(mdl/relpath).convert('RGBA')
        reread=Image.open(io.BytesIO(webp)).convert('RGBA')
        assert reread.size==rgba.size==(4096,4096)
        assert not ImageChops.difference(rgba,reread).getbbox(alpha_only=False)
        print('RGBA round-trip verified',relpath,flush=True)
        del reread,rgba
    html=(proj/'index.html').read_text(encoding='utf8')
    for src in re.findall('<script src="([^"]+)"',html):
        assert (proj/src).is_file() and '://' not in src
    assert all(p.suffix.lower() not in {'.mp4','.webm','.mov','.avi','.gif','.psd','.exe'} for p in proj.rglob('*') if p.is_file())
    print('Project defaults, expressions, textures and local files valid',flush=True)

def bundle():
    dest=root/'Prism_WallpaperEngine.zip'
    pages=[root/'预览.html',root/'使用说明.md']
    files=sorted(p for p in project.rglob('*') if p.is_file())+pages
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:z.write(p,p.relative_to(root).as_posix())
    print('Archive',dest.name,'files',len(files),'bytes',dest.stat().st_size,flush=True)
    with tempfile.TemporaryDirectory(prefix='unpacked_',dir=root/'work') as unpack:
        folder=Path(unpack)
        with ZipFile(dest,'r') as z:
            assert z.testzip() is None
            z.extractall(folder)
        for p in files:assert sha(p)==sha(folder/p.relative_to(root)),p.name
        verify(folder)
        demo(folder)
        with browser(1366,768,opts='',base=(folder/'Prism/index.html').as_uri(),hardware=True) as page:
            a=diagnostics(page)
            assert a['expression']==0
            page.mouse.click(*a['hit'])
            page.wait_for_function('Prism.motion.index>0')
            b=diagnostics(page)
            page.wait_for_function('Prism.motion.index===0',timeout=12500)
            c=diagnostics(page)
            assert 3.55<c['t']-b['t']<4.4
            assert max(a['err'],b['err'],c['err'])==0
            print('Unpacked copy, click, and return verified',flush=True)
    info=dict(archive=dest.name,size=dest.stat().st_size,sha256=sha(dest),files={str(p.relative_to(root).as_posix()):sha(p) for p in files},
              psd={p.name:sha(p) for p in (root/'art/PSD').glob('*.psd')})
    (root/'work/checks/archive.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
    (root/'SHA256.txt').write_text(info['sha256']+'  '+dest.name+'\n'+''.join(v+'  art/PSD/'+k+'\n' for k,v in info['psd'].items()),encoding='ascii')
    print('Verified',info['sha256'],flush=True)
if __name__=='__main__':bundle()
