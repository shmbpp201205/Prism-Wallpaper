"""Read-only capture of the connected phone's wallpaper host for interoperability.

Does not install packages, call su, change settings or apply wallpaper.
Private host APKs stay in ../work/miui-reference/device; never in a release archive.
"""
from pathlib import Path
import argparse
import json
import subprocess

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--serial",required=True)
    args=parser.parse_args()
    assert not args.serial.startswith("emulator-"),"Select the physical phone explicitly"
    target=Path(__file__).resolve().parent.parent/"work/miui-reference/device"
    target.mkdir(parents=True,exist_ok=True)
    def adb(*a):
        p=subprocess.run(["adb","-s",args.serial,*a],capture_output=True,timeout=60)
        if p.returncode:raise RuntimeError((p.stdout+p.stderr).decode("utf-8","replace"))
        return p.stdout.decode("utf-8","replace")
    build={}
    for prop in ("ro.product.model","ro.product.device","ro.build.version.incremental",
                 "ro.build.version.sdk","ro.mi.os.version.name","ro.mi.os.version.incremental"):
        build[prop]=adb("shell","getprop",prop).strip()
    (target/"build.json").write_text(json.dumps(build,ensure_ascii=False,indent=2),"utf-8")
    for name in ("com.miui.miwallpaper","com.android.thememanager","com.miui.aod"):
        paths=adb("shell","pm","path",name)
        (target/(name+"-package.txt")).write_text(adb("shell","dumpsys","package",name),"utf-8")
        for i,path in enumerate(paths.splitlines()):
            if path.startswith("package:"):
                dest=target/(name+("-"+str(i) if i else "")+".apk")
                print("Reading",name,i,flush=True)
                adb("pull",path[len("package:"):].strip(),str(dest))
    for table,key in (("secure","super_wall_paper_service_name"),("secure","aod_using_super_wallpaper"),
                      ("secure","doze_always_on"),("system","lock_wallpaper_provider_authority")):
        build[table+"/"+key]=adb("shell","settings","get",table,key).strip()
    (target/"wallpaper-state.json").write_text(json.dumps(build,ensure_ascii=False,indent=2),"utf-8")
    (target/"wallpaper-service.txt").write_text(adb("shell","dumpsys","wallpaper"),"utf-8")
    print("Read-only inspection saved:",target)
    print(json.dumps(build,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
