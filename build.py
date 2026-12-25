"""Build the APK using a JDK and Android SDK tools, without Gradle or network access.

Local prepared toolchain: python build.py --toolchain ../work/android-build
Standard installation: set JAVA_HOME and ANDROID_HOME; python build.py
"""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")


def run(arguments, **kwargs):
    command = [str(x) for x in arguments]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", **kwargs)
    if result.returncode:
        print(result.stdout)
        print(result.stderr)
        raise SystemExit(result.returncode)
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip()[-5000:])

def clear_generated(path, workspace):
    """Remove only a checked build/staging child, never the workspace itself."""
    resolved = path.resolve()
    parent = workspace.resolve()
    if resolved == parent or not resolved.is_relative_to(parent):
        raise ValueError("Build cleanup outside its workspace: " + str(resolved))
    if resolved.exists():
        shutil.rmtree(resolved)


def main():
    global ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--toolchain", type=Path)
    parser.add_argument("--bridge", action="store_true", help="Build the optional LSPosed event module.")
    parser.add_argument("--system", action="store_true", help="Build the preinstalled wallpaper variant for the root module.")
    parser.add_argument("--host-test",action="store_true",help="Build emulator-only protocol host, not part of release.")
    args = parser.parse_args()
    if sum((args.bridge,args.system,args.host_test))>1:
        parser.error("--bridge, --system and --host-test are mutually exclusive")
    final_root = ROOT
    selected="tests/miui-host" if args.host_test else "bridge" if args.bridge else "app"
    manifest_tree=ET.parse(ROOT / selected / "AndroidManifest.xml")
    version=manifest_tree.getroot().attrib["{http://schemas.android.com/apk/res/android}versionName"]
    version_code=manifest_tree.getroot().attrib["{http://schemas.android.com/apk/res/android}versionCode"]
    # Android's Windows aapt2/zipalign still use narrow filesystem APIs.
    if not str(ROOT).isascii():
        stage_dir = tempfile.TemporaryDirectory(prefix="PrismBuild-")
        stage = Path(stage_dir.name)
        stage.mkdir(parents=True, exist_ok=True)
        clear_generated(stage / selected, stage)
        for name in ("app", "bridge", "vendor", "keys", "tests/miui-host"):
            if (ROOT / name).exists():
                shutil.copytree(ROOT / name, stage / name, dirs_exist_ok=True)
        ROOT = stage
    toolchain = args.toolchain.resolve() if args.toolchain else None
    if toolchain:
        java = next((toolchain / "jdk").glob("*/bin/java.exe")).parent
        tools = next((toolchain / "build-tools").rglob("aapt2.exe")).parent
        android = next((toolchain / "platform").rglob("android.jar"))
    else:
        java = Path(os.environ["JAVA_HOME"]) / "bin"
        sdk = Path(os.environ.get("ANDROID_HOME", os.environ.get("ANDROID_SDK_ROOT", "")))
        tools = sorted((sdk / "build-tools").iterdir())[-1]
        android = sorted((sdk / "platforms").glob("*/android.jar"))[-1]
    if not str(android).isascii():
        platform_copy = ROOT / "toolchain/android.jar"
        platform_copy.parent.mkdir(exist_ok=True)
        if not platform_copy.exists() or platform_copy.stat().st_size != android.stat().st_size:
            shutil.copy2(android, platform_copy)
        android = platform_copy
    executable = lambda name: java / (name + ".exe" if os.name == "nt" else name)
    tool = lambda name: tools / (name + ".exe" if os.name == "nt" else name)
    app = ROOT / selected
    if args.host_test:
        (app / "res").mkdir(exist_ok=True)
        (app / "assets").mkdir(exist_ok=True)
    if args.system:
        system_app = ROOT / "system-app"
        clear_generated(system_app, ROOT)
        shutil.copytree(app, system_app, dirs_exist_ok=True)
        app = system_app
        manifest = app / "AndroidManifest.xml"
        manifest.write_text(manifest.read_text("utf-8")
            .replace('android:versionCode="'+version_code+'"', 'android:versionCode="'+str(int(version_code)+1)+'"')
            .replace('android:versionName="'+version+'"', 'android:versionName="'+version+'-system"')
            .replace("<uses-sdk", '<uses-permission android:name="android.permission.AMBIENT_WALLPAPER"/>\n    <uses-sdk'),
            "utf-8")
        for name in ("wallpaper.xml", "prism.xml"):
            description = app / "res/xml" / name
            description.write_text(description.read_text("utf-8").replace(
                'supportsAmbientMode="false"', 'supportsAmbientMode="true"'), "utf-8")
    build = ROOT / ("build-host" if args.host_test else "build-bridge" if args.bridge else "build-system" if args.system else "build")
    classes = build / "classes"
    generated = build / "generated"
    for path in (classes, generated, build / "dex"):
        clear_generated(path, ROOT)
    for path in (classes, generated, build / "dex", ROOT / "dist", ROOT / "keys"):
        path.mkdir(parents=True, exist_ok=True)
    framework = ROOT / "vendor/framework"
    core = ROOT / "vendor/Live2DCubismCore.aar"
    if not args.bridge and not args.host_test and not core.exists():
        raise SystemExit("Missing vendor/Live2DCubismCore.aar. See README.")
    core_jar = build / "core.jar"
    if not args.bridge and not args.host_test:
        with zipfile.ZipFile(core) as archive:
            core_jar.write_bytes(archive.read("classes.jar"))
    compile_only = ROOT / "vendor/xposed-api-82.jar" if args.bridge else android if args.host_test else core_jar
    run([tool("aapt2"), "compile", "--dir", app / "res", "-o", build / "resources.zip"])
    run([tool("aapt2"), "link", "-o", build / "resources.apk", "--manifest",
         app / "AndroidManifest.xml", "--java", generated, "-I", android,
         "-A", app / "assets", "--auto-add-overlay", build / "resources.zip"])
    sources = sorted((app / "src").rglob("*.java"))
    if not args.bridge and not args.host_test:
        sources += sorted((framework / "java").rglob("*.java"))
    sources += sorted(generated.rglob("*.java"))
    arguments = ["-encoding", "UTF-8", "-source", "8", "-target", "8",
                 "-bootclasspath", str(android) + os.pathsep + str(tools / "core-lambda-stubs.jar"),
                 "-classpath", str(compile_only),
                 "-d", str(classes), *map(str, sources)]
    (build / "javac.args").write_text(
        "\n".join('"' + item.replace("\\", "/") + '"' for item in arguments), "utf-8")
    run([executable("javac"), "@" + str(build / "javac.args")])
    jar = build / "classes.jar"
    with zipfile.ZipFile(jar, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in classes.rglob("*.class"):
            archive.write(path, path.relative_to(classes).as_posix())
    dex_args = [executable("java"), "-cp", tools / "lib/d8.jar", "com.android.tools.r8.D8",
         "--release", "--min-api", "28", "--lib", android, "--output", build / "dex",
         jar]
    if args.bridge:
        dex_args += ["--classpath", compile_only]
    elif not args.host_test:
        dex_args += [core_jar]
    run(dex_args)
    unsigned = build / "unsigned.apk"
    with zipfile.ZipFile(unsigned, "w") as archive:
        with zipfile.ZipFile(build / "resources.apk") as resources:
            for item in resources.infolist():
                archive.writestr(item.filename, resources.read(item.filename),
                                 compress_type=(zipfile.ZIP_STORED if item.filename == "resources.arsc"
                                                else zipfile.ZIP_DEFLATED))
        for path in (build / "dex").glob("*.dex"):
            archive.write(path, path.name, compress_type=zipfile.ZIP_DEFLATED)
        if not args.bridge and not args.host_test:
            with zipfile.ZipFile(core) as source:
                for item in source.namelist():
                    if item.startswith(("jni/arm64-v8a/", "jni/x86_64/")) and item.endswith(".so"):
                        archive.writestr("lib/" + item[4:], source.read(item), compress_type=zipfile.ZIP_STORED)
    aligned = build / "aligned.apk"
    run([tool("zipalign"), "-P", "16", "-f", "4", unsigned, aligned])
    key = Path(os.environ.get("PRISM_SIGNING_FILE", ROOT / "keys/personal.jks")).resolve()
    if not key.exists():
        run([executable("keytool"), "-genkeypair", "-keystore", key, "-storepass",
             "android", "-keypass", "android", "-alias", "wallpaper", "-keyalg", "RSA",
             "-keysize", "3072", "-validity", "10000", "-dname", "CN=Shiroko Personal Wallpaper"])
    output = ROOT / ("dist/EmulatorProtocolHost.apk" if args.host_test else
                     "dist/ShirokoMiuiAdapter-"+version+".apk" if args.bridge else
                     "dist/ShirokoSuperWallpaper-"+version+"-system.apk" if args.system else
                     "dist/ShirokoSuperWallpaper-"+version+".apk")
    signer = tools / "lib/apksigner.jar"
    run([executable("java"), "-jar", signer, "sign", "--ks", key, "--ks-key-alias",
         "wallpaper", "--ks-pass", "pass:android", "--key-pass", "pass:android",
         "--out", output, aligned])
    run([executable("java"), "-jar", signer, "verify", "--verbose", output])
    run([tool("zipalign"), "-c", "-P", "16", "4", output])
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    (ROOT / "dist" / (output.stem + ".sha256")).write_text(
        digest + "  " + output.name + "\n", "ascii")
    if ROOT != final_root:
        shutil.copytree(ROOT / "dist", final_root / "dist", dirs_exist_ok=True)
        shutil.copytree(ROOT / "keys", final_root / "keys", dirs_exist_ok=True)
        output = final_root / "dist" / output.name
    print("APK:", output)
    print("SHA256:", digest)


if __name__ == "__main__":
    main()
