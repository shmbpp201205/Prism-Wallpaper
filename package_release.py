"""Package the reversible system-app module and a source archive."""
from pathlib import Path
import hashlib
import json
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
VERSION = ET.parse(ROOT / "app/AndroidManifest.xml").getroot().get(
    "{http://schemas.android.com/apk/res/android}versionName")


def main():
    DIST.mkdir(exist_ok=True)
    module = DIST / f"ShirokoSuperWallpaper-RootModule-{VERSION}.zip"
    system_path="system/app/ShirokoSuperWallpaper"+VERSION.replace(".","_")+"/ShirokoSuperWallpaper.apk"
    with zipfile.ZipFile(module, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted((ROOT / "root-module").rglob("*")):
            if not path.is_file():
                continue
            data = path.read_bytes().replace(b"\r\n", b"\n")
            archive.writestr(path.relative_to(ROOT / "root-module").as_posix(), data)
        archive.write(DIST / f"ShirokoSuperWallpaper-{VERSION}-system.apk",
                      system_path)
    with zipfile.ZipFile(module) as archive:
        assert archive.testzip() is None
        assert "module.prop" in archive.namelist()
        assert system_path in archive.namelist()
    sources = DIST / f"ShirokoSuperWallpaper-Source-{VERSION}.zip"
    with zipfile.ZipFile(sources, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for folder in ("app", "bridge", "vendor", "root-module", "licenses", "tests", "tools"):
            for path in sorted((ROOT / folder).rglob("*")):
                if path.is_file() and path.suffix not in (".mp4", ".partial"):
                    if folder == "tests" and not (
                        path.suffix in (".java", ".py")
                        or "miui-host" in path.relative_to(ROOT / folder).parts
                        or path.name in ("elf-alignment.json", "integration-final.json", "android-log.txt",
                                         "miui-protocol-final.json","miui-protocol-log.txt",
                                         "catalog-interop.txt", "k90-validation.json",
                                         "halo-render-final.json", "aod-compatibility.md")
                        or path.name.endswith("-final.png")
                    ):
                        continue
                    archive.write(path, Path(ROOT.name) / path.relative_to(ROOT))
        for filename in ("build.py", "package_release.py", "inspect_hyperos.py", "README.md"):
            archive.write(ROOT / filename, Path(ROOT.name) / filename)
    installer = DIST / f"白子超级壁纸-K90-小米接口版-{VERSION}.zip"
    with zipfile.ZipFile(installer, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for filename in (f"ShirokoSuperWallpaper-{VERSION}.apk",
                         f"ShirokoMiuiAdapter-{VERSION}.apk",
                         module.name):
            archive.write(DIST / filename, "dist/" + filename)
        archive.write(ROOT / "README.md", "安装说明.md")
        if (DIST / "预览.png").exists():
            archive.write(DIST / "预览.png", "预览.png")
    manifest = []
    release_names = {
        f"ShirokoSuperWallpaper-{VERSION}.apk",
        f"ShirokoSuperWallpaper-{VERSION}-system.apk",
        f"ShirokoMiuiAdapter-{VERSION}.apk",
        module.name, sources.name, installer.name,
    }
    for path in sorted(DIST.iterdir()):
        if path.name in release_names:
            manifest.append({
                "file": path.name, "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
            })
    (DIST / "release-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), "utf-8")
    (DIST / "SHA256.txt").write_text(
        "".join(item["sha256"] + "  " + item["file"] + "\n" for item in manifest), "utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
