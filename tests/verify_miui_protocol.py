"""Exercise actual Xiaomi command names through an emulator window token."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
SERIAL="emulator-5580"
def adb(*args):
    r=subprocess.run(["adb","-s",SERIAL,*args],capture_output=True,timeout=30)
    assert r.returncode==0,(r.stdout+r.stderr).decode("utf-8","replace")
    return r.stdout.decode("utf-8","replace")
def stats():
    text=adb("shell","dumpsys","activity","service","com.shiroko.wallpaper/.ShirokoWallpaperService")
    a=re.search(r"mode=(\d).*frames=(\d+).*error=([^\r\n]*)",text)
    b=re.search(r"miuiMode=(-?\d+) lastCommand=([^\s]+)",text)
    assert a and b,text
    assert not a[3],text
    return {"mode":int(a[1]),"frames":int(a[2]),"command":b[2]}
def command(name,x=0,y=0,expected_mode=None):
    adb("shell","am","force-stop","com.shiroko.testhost")
    adb("shell","am","start","-W","-n","com.shiroko.testhost/.HostActivity",
        "--es","command",name,"--ei","x",str(x),"--ei","y",str(y))
    deadline=time.monotonic()+15
    while time.monotonic()<deadline:
        current=stats()
        if current["command"]==name and (
                expected_mode is None or current["mode"]==expected_mode):return current
        time.sleep(.3)
    raise AssertionError(name)
def main():
    assert "ranchu" in adb("shell","getprop","ro.hardware"),"Disposable emulator only"
    adb("logcat","-c")
    version=ET.parse(ROOT/"app/AndroidManifest.xml").getroot().get(
        "{http://schemas.android.com/apk/res/android}versionName")
    results={"apk_sha256":hashlib.sha256(
        (ROOT/("dist/ShirokoSuperWallpaper-"+version+".apk")).read_bytes()).hexdigest(),
        "actual_hyperos_host_tested":False,"states":[]}
    for name,mode in [("action_force_lock",1),("action_desk",0),("action_force_aod",2)]:
        value=command(name,expected_mode=mode)
        assert value["mode"]==mode,value
        time.sleep(1.5)
        assert stats()["mode"]==mode,"System polling must not overwrite Xiaomi command"
        results["states"].append(stats())
    time.sleep(.7)
    a=stats();time.sleep(1);b=stats()
    assert a["frames"]==b["frames"],(a,b)
    results["static_aod_frames"]=[a["frames"],b["frames"]]
    offset=command("action_aod_offset",8,-12)
    time.sleep(.7)
    changed=stats()
    assert changed["mode"]==2 and changed["frames"]>b["frames"],changed
    time.sleep(1)
    assert stats()["frames"]==changed["frames"],"AOD offset must settle"
    results["offset"]=changed
    back=command("action_lock",expected_mode=1)
    assert back["mode"]==1,back
    back=command("action_desk",expected_mode=0)
    assert back["mode"]==0,back
    log=adb("logcat","-d","-s","Shiroko:I","ShirokoHost:I","AndroidRuntime:E")
    assert "FATAL EXCEPTION" not in log and "Render failure" not in log,log
    assert "Discovered com.shiroko.wallpaper.superwallpaper.ShirokoSuperWallpaper id=shiroko" in log,log
    assert "Discovered com.shiroko.wallpaper.superwallpaper.ShirokoPreviewSuperWallpaper id=shiroko" in log,log
    (ROOT/"tests/miui-protocol-log.txt").write_text(log,"utf-8")
    (ROOT/"tests/miui-protocol-final.json").write_text(json.dumps(results,indent=2),"utf-8")
    print(json.dumps(results,indent=2))
if __name__=="__main__":main()
