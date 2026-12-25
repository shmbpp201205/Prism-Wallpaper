"""Bundle the editable project. Exclude caches, trial documents, downloads,
and any supersampling studies. Exercise a clean copy before delivery."""
from deliver import *
import subprocess

def selected_files():
    files=[]
    for n in ['Prism','tools','art','Preview']:
        files.extend(p for p in (root/n).rglob('*') if p.is_file() and
                     '__pycache__' not in p.parts and p.suffix.lower() not in {'.tmp','.pyc','.log'})
    files.extend([root/n for n in ['使用说明.md','制作与验证.md','预览.html']])
    return sorted(files)

def command(cwd,args):
    ret=subprocess.run(args,cwd=cwd,stderr=subprocess.STDOUT,stdout=subprocess.PIPE)
    if ret.returncode:
        print(ret.stdout[-650:].decode('utf8','replace'))
        raise RuntimeError('Failed in fresh copy: '+str(args[0]))
    return ret.stdout.decode('utf8','replace')

def main():
    dest=root/'Prism_Editable.zip'
    runtime=root/'Prism_WallpaperEngine.zip'
    files=selected_files()
    assert len(list((root/'art/paths').glob('*.json')))==89
    assert len(list((root/'art/painted').glob('*.png')))==89
    assert len(list((root/'art/PSD').glob('*.psd')))==3
    assert not any('sr4.png' in p.name for p in files)
    report=root/'work/checks'
    verification=['archive','resolutions','rig','core','simulation','react','hardware','live_gpu',
                  'Prism_Character_layers','Prism_Atmosphere_layers']
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
        for p in files:
            z.write(p,'Prism_Editable/'+p.relative_to(root).as_posix())
        for r in verification:z.write(report/(r+'.json'),'Prism_Editable/QA/'+r+'.json')
    print('Editable archive created',len(files)+len(verification),'files',dest.stat().st_size,'bytes',flush=True)
    with tempfile.TemporaryDirectory(prefix='source_副本 ',dir=root/'work') as tmp:
        with ZipFile(dest,'r') as z:
            assert z.testzip() is None
            z.extractall(tmp)
        check=Path(tmp)/'Prism_Editable'
        for p in files:assert sha(p)==sha(check/p.relative_to(root))
        print('All source files verified',flush=True)
        (check/'work/checks').mkdir(parents=True)
        (check/'work/ps').mkdir(parents=True)
        result=command(check,[sys.executable,'tools/from_psd.py'])
        assert 'All visible RGBA' in result,result
        print('Fresh character and atmosphere PSD roundtrip passed',flush=True)
        # The stand-alone binding source should rebuild the exact same MOC3.
        command(check,[sys.executable,'tools/atlas.py','dry'])
        command(check,[sys.executable,'tools/rig.py'])
        assert sha(check/'Prism/model/Prism.moc3')==sha(root/'Prism/model/Prism.moc3')
        print('MOC3 rebuilt identically from unpacked sources',flush=True)
        assert 'valid 1' in command(check,['node.exe','tools/check_core.cjs'])
        # Test the importer's backup and write behaviour using only a
        # throwaway, deliberately blanked paint plate in this isolated copy.
        pen=check/'art/painted/RestLidR.png'
        old=sha(pen)
        im=Image.open(pen).convert('RGBA')
        im.putpixel((6,6),(157,63,221,255))
        im.save(pen)
        mod=sha(pen)
        assert old!=mod
        info=command(check,[sys.executable,'tools/from_psd.py','--apply','--only','character'])
        assert 'Updated 1 inputs' in info,info
        backup=next((check/'work/psd-import').glob('*/before/RestLidR.png'))
        assert sha(backup)==mod
        assert 'All visible RGBA' in command(check,[sys.executable,'tools/from_psd.py','--only','character'])
        print('Backup and import test passed in disposable working copy',flush=True)
    inventory=[runtime,dest,*sorted((root/'art/PSD').glob('*.psd'))]
    (root/'SHA256.txt').write_text(''.join(sha(f)+'  '+f.relative_to(root).as_posix()+'\n' for f in inventory),encoding='ascii')
    print('Editable archive verified',flush=True)
if __name__=='__main__':main()
