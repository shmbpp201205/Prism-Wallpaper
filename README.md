# Prism Wallpaper · 棱光超级壁纸

[中文](#中文) · [English](#english) · [v1.5.5](https://github.com/shmbpp201205/Prism-Wallpaper/releases/tag/v1.5.5) · [白子 / Shiroko v1.4.1](https://github.com/shmbpp201205/Prism-Wallpaper/releases/tag/v1.4.1)

![棱光 · Prism — day and night](desktop/Preview/昼夜对照.jpg)

| 下载 · Downloads | 内容 · Contents |
| --- | --- |
| [Android · REDMI K90](https://github.com/shmbpp201205/Prism-Wallpaper/releases/download/v1.5.5/Prism-K90-1.5.5.zip) | LSPosed 适配器 + KernelSU 模块 / Adapter APK and system module |
| [Wallpaper Engine](https://github.com/shmbpp201205/Prism-Wallpaper/releases/download/v1.5.5/Prism-WallpaperEngine-1.5.5.zip) | 电脑端完整工程与离线预览 / Ready-to-use web wallpaper and offline preview |
| [Live2D](https://github.com/shmbpp201205/Prism-Wallpaper/releases/download/v1.5.5/Prism-Live2D-1.5.5.zip) | MOC3、4 张 4096 贴图、6 个表情及待机动作 / Model, four 4K textures, six expressions and idle motion |
| [设计素材 · Design kit](https://github.com/shmbpp201205/Prism-Wallpaper/releases/download/v1.5.5/Prism-Design-1.5.5.zip) | 7 份 PSD、89 个拆件、绘图路径与手机版素材 / Layered PSDs, PNG parts, paths and mobile artwork |
| [源码 · Source](https://github.com/shmbpp201205/Prism-Wallpaper/archive/refs/tags/v1.5.5.zip) | Android、桌面网页、绘图和绑定脚本 / Android, desktop, painting and rigging code |

## 中文

手机上，息屏月弧在唤醒时放大成月面，解锁后进入棱光的 Live2D 桌面。电脑端支持昼夜主题、视线跟随、点击表情和超宽屏构图。两个平台共用角色模型，分别实现交互与渲染。

### 手机安装

实测配置：REDMI K90、HyperOS 3 `OS3.0.4.0.WPKCNXM`、KernelSU + NoMount、LSPosed。其他系统版本的小米内部接口可能不同。

1. **先解压 K90 外层压缩包**。安装 `dist/ShirokoMiuiAdapter-1.5.5.apk`。文件名保留旧项目名，LSPosed 内显示为「棱光 · Prism 超级壁纸」。
2. 启用模块，勾选壁纸 `com.miui.miwallpaper`、系统界面 `com.android.systemui`、息屏 `com.miui.aod` 和设置 `com.android.settings`。
3. 在 KernelSU 安装里面的 `dist/ShirokoSuperWallpaper-RootModule-1.5.5.zip`，重启并解锁。新版保留白子入口和原有配置。普通测试 APK 不要与系统版混装。
4. 在小米「超级壁纸」列表选择带 **Distorted Fate / Sakuzyo** 的月球封面，预览后点「应用」。也可从「设置 → Live2D动态超级壁纸 → 棱光 · Prism」进入。没有桌面启动图标。
5. 在系统中开启息屏显示。壁纸设置提供锁屏联动、月弧衬托时钟、定时移动和通知开关。可编辑或恢复锁屏文字，调整桌面配色、位置、大小、视差和帧率。选「柔和」经晨空或星空淡入桌面；选「原版」恢复原光效。在内嵌预览中依次点锁屏、桌面即可对比。

找不到入口时先核对四个作用域并重启。卸载前切回系统静态壁纸，再停用并移除系统模块和适配器，重启。

![锁屏到桌面 · Soft unlock](Artwork/Prism-1.5.5-soft.jpg)

### 电脑端与模型

解压 Wallpaper Engine 包，把整个 `Prism` 文件夹复制到 `wallpaper_engine/projects/myprojects/`，确认 `Prism/project.json` 与 `index.html` 同级。用 Wallpaper Engine 打开本地项目。也可直接打开 `预览.html`，或在浏览器打开 `Prism/index.html`，按 T 切换昼夜。点击脸部会触发临时表情。详见[桌面使用说明](desktop/使用说明.md)。

独立模型用 `Prism/Prism.model3.json` 加载。此工程用脚本直接生成 `.moc3`，没有 Cubism Editor 的 `.cmo3`。修改拆件用 PSD，修改网格与参数用 `desktop/tools/rig.py`。背景、物理响应和点击逻辑由壁纸程序驱动。

### 实现与修改

- `app/src/com/shiroko/wallpaper/`：WallpaperService 接收状态，RenderHub 在共享 GL 线程分别绘制预览与实际壁纸。PrismRenderer 将月面、光束、文字与 Live2D 分层合成，柔和模式通过天空覆盖整幅场景，避免单独淡化角色零件。
- `bridge/` 为小米原生目录和系统设置提供入口，同步原生息屏时钟的位置。`root-module/` 挂载声明息屏权限的系统版 APK。`tools/lunar_light.py` 生成月面光效，`tools/cover.py` 重制封面。
- `desktop/Prism/runtime/` 管理 WebGL、交互和 Wallpaper Engine 属性。`desktop/art/painted/` 内含全部 PNG 拆件，可直接重建。要改 PSD，将设计包解压到干净的源码根目录，保留同名目录层级。`Prism_Character.psd` 和 `Prism_Atmosphere.psd` 是拆件源，`Prism_Composition.psd` 是构图稿；`Artwork/` 含手机端月面、月弧与精修版。详见[制作与验证](desktop/制作与验证.md)。

### 构建

安卓：Python 3.12、JDK 21、Android SDK Platform 36、Build Tools 36.0.0。设置 `JAVA_HOME` 和 `ANDROID_HOME`。从 [Live2D 官方](https://www.live2d.com/en/sdk/download/java/) 获取 Cubism SDK for Java 5 R6，把 Core 放到 `vendor/Live2DCubismCore.aar`。在仓库根目录执行下方命令，输出到 `dist/`。无需 Gradle 或作者私钥。首次构建自动生成本地测试签名 `keys/personal.jks`，请勿提交。不同签名无法覆盖安装，切换签名前需备份并卸载旧版。

```sh
python build.py
python build.py --bridge
python build.py --system
python package_release.py
```

电脑：运行成品无需编译。改图集或绑定时，在 Windows 下使用 Python 3.12、Node.js 24 和 PowerShell。从仓库根目录执行：

```powershell
cd desktop
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r tools/requirements.txt
.\tools\rebuild.ps1 -Mode Pack
# 修改 PSD 后先 Check，再用 Import 替代 Pack / After editing PSDs, use Check then Import instead of Pack.
# .\tools\rebuild.ps1 -Mode Check
# .\tools\rebuild.ps1 -Mode Import
cd ..
python tools/sync_prism.py
```

最后一步将模型、动作和四张 2048 图集同步到安卓工程，之后重新构建 APK。只改电脑端时跳过同步。`Repaint` 会用 Photoshop 脚本覆盖美术文件，请在副本中运行。

## English

Prism expands a lunar crescent on the always-on display into a moonlit lock screen, then reveals an animated Live2D home screen. The desktop version shares the character rig and adds mouse tracking, expressions and responsive framing. Choose the appropriate download in the table above.

### HyperOS installation

Tested on REDMI K90, HyperOS 3 `OS3.0.4.0.WPKCNXM`, KernelSU with NoMount and LSPosed. The Xiaomi interfaces are specific to this build. Other devices and ROMs have not been verified.

1. **Extract the outer K90 archive**. Install `dist/ShirokoMiuiAdapter-1.5.5.apk`. The filenames retain the previous project name for upgrade compatibility. Enable **棱光 · Prism 超级壁纸** in LSPosed.
2. Select Wallpaper (`com.miui.miwallpaper`), System UI (`com.android.systemui`), Always-on display (`com.miui.aod`) and Settings (`com.android.settings`).
3. Install the inner `dist/ShirokoSuperWallpaper-RootModule-1.5.5.zip` in KernelSU, then reboot and unlock once. Do not install the standalone test APK alongside the system module. The Shiroko card remains available.
4. Select the **Distorted Fate / Sakuzyo** moon card in Xiaomi Super Wallpapers. Preview, then tap Apply. Settings → Live2D动态超级壁纸 → 棱光 · Prism also opens the controls. There is no launcher icon.
5. Enable AOD in the system. Choose a linked clock or a crescent behind the clock; movement and notification icons are independent. Edit or reset the lock captions, adjust framing, parallax, frame rate and theme. Select 柔和 (Soft, default) or 原版 (Original) and tap 锁屏 (Lock) then 桌面 (Home) to compare.

If the entry is missing, check the four scopes and reboot. To remove the wallpaper, switch to a stock wallpaper, remove the system module and adapter, then reboot.

### Wallpaper Engine and Live2D

Extract the desktop archive. Copy the entire `Prism` directory to `wallpaper_engine/projects/myprojects/`. Keep `project.json` next to `index.html`. Select the local wallpaper in Wallpaper Engine or open `预览.html` offline. In a browser, open `Prism/index.html` and press T to switch skies. Click the face for a temporary expression. Adjust quality, gaze, motion, butterflies and particles in Wallpaper Engine properties.

For the standalone runtime model, load `Prism/Prism.model3.json`. The Python rig generates MOC3 directly; there is no Cubism Editor `.cmo3` project. The wallpaper supplies the scenery, physics and click behavior. For mesh and parameter changes, edit `desktop/tools/rig.py`.

### Implementation and rebuild

- Android: `app/` contains the wallpaper services, shared OpenGL rendering thread and PrismRenderer. Soft unlock fades the whole scene through the morning or night sky so overlapping character parts stay opaque. `bridge/` adds native catalog cards, Settings controls and clock position updates. `root-module/` mounts the system APK for ambient display support.
- Use Python 3.12, JDK 21, Android SDK Platform 36 and Build Tools 36.0.0. Set `JAVA_HOME` and `ANDROID_HOME`. Obtain [Cubism SDK for Java 5 R6](https://www.live2d.com/en/sdk/download/java/) and place its proprietary Core at `vendor/Live2DCubismCore.aar`. Run the four `python` commands in the build section above from the repository root. Output goes to `dist/`. No Gradle or original signing key is required. Keep the locally generated test keystore private. Back up your settings and remove the previous installation before changing signers.
- Desktop: edit JavaScript in `desktop/Prism/runtime/` for WebGL rendering, motion and property callbacks. The web wallpaper runs without a build. Use the PowerShell block above with Python 3.12 and Node.js 24 to regenerate textures and the rig from the included PNGs. The optional `tools/sync_prism.py` copies the rebuilt model, idle motion and four 2K atlases to Android before building the APK.
- For PSD edits, merge the design ZIP into a fresh checkout. In `desktop/art/PSD`, edit Character or Atmosphere while preserving layer names and bounds. Composition is a proof, not an input. Run `Check` then `Import` in place of `Pack`. Photoshop 2024 is used for repainting; `Repaint` overwrites artwork. Phone layers are under `Artwork/`, with `-PS.psd` for the retouched versions.

### 验证与许可 · Verification and credits

安卓已独立签名编译；桌面端已核对 PSD 拆件、模型重建、贴图和 Edge 离线交互，未在 Wallpaper Engine 客户端内实测。Android was rebuilt with a separate signing key. Desktop checks covered PSD parts, identical MOC3 regeneration, texture consistency and offline interaction in Edge, not the Wallpaper Engine client itself.

[Desktop notices](desktop/Prism/NOTICE.txt) · [Rig writer](desktop/tools/vendor/LICENSE.txt) · [Saira](licenses/Saira-OFL.txt) · [Shiroko](licenses/官网资源来源.json) · [Halo](licenses/Kivo光环来源.json) · [SDK notices](licenses/)

非官方个人项目。第三方素材、字体和 SDK 的权利归各自所有者。Unofficial personal project. Third-party assets, fonts and SDKs remain subject to their respective owners’ terms. Xposed API 82 is a compile-time dependency.
