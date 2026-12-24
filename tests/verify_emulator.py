"""Integration checks on a disposable Android 16 emulator, never a physical phone."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tests"

class PendingRender(Exception):
    pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--serial", default="emulator-5580")
    args = parser.parse_args()
    assert args.serial.startswith("emulator-"), "Use a disposable emulator only"
    command = ["adb", "-s", args.serial]

    def adb(*arguments, binary=False):
        result = subprocess.run(command + list(arguments), capture_output=True, timeout=40)
        if result.returncode:
            raise RuntimeError((result.stdout + result.stderr).decode("utf-8", "replace"))
        return result.stdout if binary else result.stdout.decode("utf-8", "replace")

    def shell(*arguments):
        return adb("shell", *arguments)

    def capture(name):
        data = adb("exec-out", "screencap", "-p", binary=True)
        (OUT / name).write_bytes(data)
        return Image.open(io.BytesIO(data)).convert("RGB")

    def wait(condition, seconds=25):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                value = condition()
            except PendingRender:
                value = None
            if value:
                return value
            time.sleep(.4)
        raise AssertionError("Timed out waiting for emulator state")

    def service():
        return shell("dumpsys", "activity", "service",
                     "com.shiroko.wallpaper/.ShirokoWallpaperService")

    def stats():
        text = service()
        matches = re.findall(r"visible=(true|false) interactive=(true|false) mode=(\d)"
                             r" size=(\d+)x(\d+) frames=(\d+) animationSeconds=([\d.]+) error=([^\r\n]*)", text)
        if not matches and re.search(r"not drawn error=[\r\n]",text):
            raise PendingRender()
        assert matches, text
        fields = matches[-1]
        assert not fields[7], text
        return {"visible": fields[0] == "true", "interactive": fields[1] == "true",
                "mode": int(fields[2]), "width": int(fields[3]), "height": int(fields[4]),
                "frames": int(fields[5]), "animation_seconds": float(fields[6])}

    def tap_text(label):
        shell("uiautomator", "dump", "/sdcard/shiroko-test-window.xml")
        tree = ET.fromstring(shell("cat", "/sdcard/shiroko-test-window.xml"))
        for node in tree.iter("node"):
            if node.attrib.get("text") == label:
                x1, y1, x2, y2 = map(int, re.findall(r"\d+", node.attrib["bounds"]))
                shell("input", "tap", str((x1+x2)//2), str((y1+y2)//2))
                return
        raise AssertionError("Missing UI text " + label)

    version=ET.parse(ROOT/"app/AndroidManifest.xml").getroot().get(
        "{http://schemas.android.com/apk/res/android}versionName")
    apk = ROOT / ("dist/ShirokoSuperWallpaper-"+version+".apk")
    result = {"apk_sha256": hashlib.sha256(apk.read_bytes()).hexdigest(),
              "api": shell("getprop", "ro.build.version.sdk").strip(),
              "serial": args.serial, "gpu": "Android Emulator SwiftShader",
              "physical_hyperos_device_tested": False}
    adb("install", "--no-incremental", "-r", str(apk))
    shell("settings", "put", "system", "screen_off_timeout", "1800000")
    shell("input", "keyevent", "224")
    shell("wm", "dismiss-keyguard")
    adb("logcat", "-c")
    result["launcher"] = shell("cmd","package","resolve-activity","--brief","-a","android.intent.action.MAIN","-c","android.intent.category.LAUNCHER","com.shiroko.wallpaper").strip()
    assert "com.shiroko.wallpaper/" not in result["launcher"]
    shell("am","start","-W","-a","android.service.wallpaper.CHANGE_LIVE_WALLPAPER","--ecn","android.service.wallpaper.extra.LIVE_WALLPAPER_COMPONENT","com.shiroko.wallpaper/.ShirokoWallpaperService")
    wait(lambda: "preview=true" in adb("logcat", "-d", "-s", "Shiroko:I"))
    wait(lambda: re.search(r"frames=[1-9]\d*", service()))
    time.sleep(1)
    first = capture("system-preview-final.png")
    time.sleep(1)
    second = capture("system-motion-final.png")
    diff=ImageChops.difference(first,second).crop((140,280,400,790))
    result["moving_pixels_sampled"]=sum(max(pixel)>4 for pixel in diff.getdata())
    assert result["moving_pixels_sampled"]>200
    tap_text("Set wallpaper")
    tap_text("Home screen and lock screen")
    wait(lambda: "com.shiroko.wallpaper.ShirokoWallpaperService" in shell("dumpsys", "wallpaper"))
    shell("input", "keyevent", "KEYCODE_HOME")
    wait(lambda: stats()["visible"])
    time.sleep(1)
    result["home"] = stats()
    capture("wallpaper-home-final.png")
    shell("locksettings", "set-disabled", "false")
    shell("input", "keyevent", "223")
    time.sleep(1.5)
    off1 = stats()
    time.sleep(1.5)
    off2 = stats()
    assert not off2["visible"] and off1["frames"] == off2["frames"], (off1, off2)
    result["screen_off_frames"] = [off1["frames"], off2["frames"]]
    shell("input", "keyevent", "224")
    wait(lambda: stats()["mode"] == 1)
    time.sleep(1.2)
    result["locked"] = stats()
    capture("wallpaper-lock-final.png")
    shell("wm", "dismiss-keyguard")
    wait(lambda: stats()["mode"] == 0)
    time.sleep(1.2)
    result["unlocked"] = stats()
    capture("wallpaper-unlocked-final.png")
    assert result["unlocked"]["frames"] > off2["frames"]
    # Covering the wallpaper must stop rendering even though the screen stays on.
    shell("am", "start", "-W", "-a", "android.settings.SETTINGS")
    time.sleep(1)
    hidden1 = stats()
    time.sleep(1)
    hidden2 = stats()
    assert not hidden2["visible"] and hidden1["frames"] == hidden2["frames"], (hidden1, hidden2)
    result["covered_frames"] = [hidden1["frames"], hidden2["frames"]]
    shell("input", "keyevent", "KEYCODE_HOME")
    wait(lambda: stats()["visible"])
    result["restored"] = stats()
    logs = adb("logcat", "-d", "-s", "Shiroko:V", "ShirokoCubism:V", "AndroidRuntime:E")
    assert "FATAL EXCEPTION" not in logs and "Render failure" not in logs, logs[-5000:]
    (OUT / "android-log.txt").write_text(logs, "utf-8")
    (OUT / "integration-final.json").write_text(json.dumps(result, indent=2), "utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
