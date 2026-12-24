"""Capture actual native rendering on the disposable emulator, including wake GIF."""
from pathlib import Path
import json
import re
import subprocess
import time
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent
SERIAL="emulator-5580"

def adb(*args):
    p=subprocess.run(["adb","-s",SERIAL,*map(str,args)],capture_output=True,timeout=45)
    assert p.returncode==0,(p.stdout+p.stderr).decode("utf-8","replace")
    return p.stdout

def stats():
    text=adb("shell","dumpsys","activity","service",
        "com.shiroko.wallpaper/.ShirokoWallpaperService").decode("utf-8","replace")
    m=re.search(r"mode=(\d).*frames=(\d+).*error=([^\r\n]*)",text)
    return None if not m else {"mode":int(m[1]),"frames":int(m[2]),"error":m[3]}

def command(action,mode):
    adb("shell","am","force-stop","com.shiroko.testhost")
    adb("shell","am","start","-W","-n","com.shiroko.testhost/.HostActivity",
        "--es","command",action)
    limit=time.monotonic()+45
    while time.monotonic()<limit:
        s=stats()
        if s and s["mode"]==mode and s["frames"]>0:
            assert not s["error"],s
            time.sleep(.4)
            return s
        time.sleep(.2)
    raise AssertionError("Scene never rendered: "+action)

def main():
    assert "ranchu" in adb("shell","getprop","ro.hardware").decode()
    adb("shell","settings","put","secure","immersive_mode_confirmations","confirmed")
    adb("shell","input","keyevent","224")
    adb("shell","wm","dismiss-keyguard")
    samples={}
    for label,mode in (("aod",2),("lock",1),("desk",0)):
        command("action_force_"+label,mode)
        path=ROOT/"tests"/("scene-"+label+"-final.png")
        path.write_bytes(adb("exec-out","screencap","-p"))
        samples[label]=stats()
    command("action_force_aod",2)
    before=stats();time.sleep(1);after=stats()
    assert before["frames"]==after["frames"],"Static halo must not redraw continuously"
    samples["static_halo_frames"]=[before["frames"],after["frames"]]
    (ROOT/"tests/halo-render-final.json").write_text(json.dumps(samples,indent=2),"utf-8")
    frames=[];durations=[]
    import io
    for action,mode in (("action_lock",1),("action_desk",0)):
        adb("shell","am","start","-W","-f","0x20000000","-n","com.shiroko.testhost/.HostActivity",
            "--es","command",action)
        for i in range(20):
            start=time.monotonic()
            im=Image.open(io.BytesIO(adb("exec-out","screencap","-p"))).convert("RGB")
            frames.append(im.resize((270,600),Image.Resampling.LANCZOS))
            time.sleep(.07)
            durations.append(max(100,round((time.monotonic()-start)*1000)))
    frames[0].save(ROOT/"dist/光环到角色-原生预览.gif",save_all=True,
        append_images=frames[1:],duration=durations,loop=0,optimize=True)
    print(json.dumps(samples,indent=2))
    print("Saved native scene screenshots and silent wake transition GIF")

if __name__=="__main__":
    main()
