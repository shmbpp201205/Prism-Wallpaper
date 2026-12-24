# 白子 · Shiroko Super Wallpaper 1.4.1

[中文](#中文) · [English](#english) · [下载 / Download](https://github.com/shmbpp201205/ShirokoSuperWallpaper/releases/tag/v1.4.1)

## 中文

为 REDMI K90 制作的 Live2D 超级壁纸。息屏时显示光环，唤醒时光环移到白子头顶，解锁后镜头拉近。实测环境：HyperOS 3 `OS3.0.4.0.WPKCNXM`、KernelSU + NoMount、LSPosed。依赖小米系统内部接口，其他机型和系统版本未验证。

### 安装和使用

1. 从 Release 下载 `ShirokoMiuiAdapter-1.4.1.apk` 和 `ShirokoSuperWallpaper-RootModule-1.4.1.zip`。不需要下载 GitHub 自动生成的源码压缩包。如果曾单独安装普通壁纸 APK，先备份配置、切换到系统壁纸并卸载普通版。
2. 安装适配 APK，在 LSPosed 启用模块并勾选下表四个作用域。在 KernelSU 安装 RootModule ZIP，重启并解锁一次。
3. 打开 **设置 → Live2D动态超级壁纸 → 白子**。入口在 Google 和「更多设置」之间，没有桌面图标。切换桌面、锁屏、息屏实时预览，点击「预览与应用」进入小米壁纸预览并应用。内嵌预览仅显示壁纸；实际时钟和通知由系统叠加。
4. 在系统中开启息屏显示。选择「锁屏联动」或「时钟与光环并排」，分别控制定时移动、通知图标。关闭移动只固定位置，时间仍更新。息屏选项下次息屏生效。设置界面跟随系统深浅色，壁纸配色独立；可调整构图、视差、解锁放大和帧率。

| LSPosed 作用域 / Scope | Package |
| --- | --- |
| 壁纸 / Wallpaper | `com.miui.miwallpaper` |
| 系统界面 / System UI | `com.android.systemui` |
| 息屏 / Always-on display | `com.miui.aod` |
| 设置 / Settings | `com.android.settings` |

**排查与卸载：** 入口缺失先检查设置作用域；只有锁屏和桌面时，确认系统版模块已挂载，并检查系统界面和息屏作用域。修改作用域后重启。卸载前换回系统壁纸，移除 Root 模块、禁用并卸载适配器，再重启。

### 实现原理

- `app/` 使用 WallpaperService、Cubism Java 和 OpenGL ES 渲染。RenderHub 管理真实壁纸与设置预览的独立 Surface，预览移出可视区时暂停。系统版通过 `root-module/` 挂载为系统应用，声明 `AMBIENT_WALLPAPER`，接收息屏状态。
- `bridge/` 在小米壁纸目录加入入口，在系统设置中嵌入配置页，通过受限的 WallpaperPreferences 接口传递预览 Surface 和选项。系统时钟负责日期、电量和通知。联动布局保留原生时钟；并排布局把时钟位移同步给光环。
- 唤醒时，SceneRenderer 从上次息屏光环位置出发，以模型光环网格的 UV 和实时顶点计算锚点，随镜头变换对齐角色。`tools/prepare_halo.py` 将光环 OBJ 和 UV 转换为运行时数据。`tests/` 包含模拟器检查和小米命令测试宿主。

### 自行构建

使用 Python 3、JDK 21、Android SDK Platform 36 和 Build Tools 36.0.0，设置 `JAVA_HOME`、`ANDROID_HOME`。从 [Live2D 官方](https://www.live2d.com/en/sdk/download/java/) 获取 Cubism SDK for Java 5 R6，把专有 Core 文件复制到 `vendor/Live2DCubismCore.aar`。从仓库根目录运行下方命令。无需 Gradle 或作者私钥。首次构建会自动生成 `keys/personal.jks`，请备份且不要提交。不同签名不能覆盖安装；切换签名时先备份，按上文卸载并清理旧安装后再安装。

```sh
python build.py
python build.py --bridge
python build.py --system
python package_release.py
```

## English

A Live2D Super Wallpaper for REDMI K90. The always-on display (AOD) shows a halo that aligns with Shiroko as the screen wakes. Unlocking brings the camera closer. Tested on HyperOS 3 `OS3.0.4.0.WPKCNXM` with KernelSU, NoMount and LSPosed. The integration uses Xiaomi internal interfaces; other devices and firmware builds are unverified.

### Installation and use

1. Download `ShirokoMiuiAdapter-1.4.1.apk` and `ShirokoSuperWallpaper-RootModule-1.4.1.zip` from Releases. If a standalone wallpaper APK is installed, back up its settings, switch to a stock wallpaper and uninstall that APK first.
2. Install the adapter APK. Enable it in LSPosed for all four packages in the table above. Install the RootModule ZIP through KernelSU, reboot and unlock once.
3. Open **Settings → Live2D动态超级壁纸 → 白子** between Google and Additional settings. There is no launcher icon. Switch between home, lock and AOD previews. Tap **预览与应用** (Preview and apply) to apply through Xiaomi’s wallpaper preview. The embedded preview renders the wallpaper layer only; the system adds the clock and notifications on the device.
4. Enable AOD in system settings. Choose the linked lock-screen clock or the side-by-side layout. Clock movement and notification icons have separate switches, effective on the next AOD session. A stationary clock still updates. Adjust framing, parallax, unlock zoom and frame rate on the same page. Settings follows system light/dark mode independently of the wallpaper.

**Troubleshooting and removal:** If the entry is missing, check the Settings scope. If only home and lock work, check the system module mount and the System UI and AOD scopes. Reboot after scope changes. To uninstall, switch to a stock wallpaper, remove the root module, disable and uninstall the adapter, then reboot.

### How it works

- `app/` renders with WallpaperService, Cubism Java and OpenGL ES. RenderHub manages separate surfaces for wallpaper and Settings, suspending off-screen previews. `root-module/` mounts the system build with the `AMBIENT_WALLPAPER` permission request for ambient callbacks.
- `bridge/` integrates with Xiaomi’s catalog and Settings. A restricted WallpaperPreferences provider relays the preview surface and options. Xiaomi renders the date, battery and notification icons. The linked layout uses the native lock-style clock; the side-by-side layout forwards its displacement to the halo.
- On wake, SceneRenderer begins at the last AOD position and tracks an anchor computed from the halo mesh’s UV coordinates and animated vertices. The camera aligns the halo with the character. `tools/prepare_halo.py` converts OBJ geometry and UV data. `tests/` includes emulator checks and a test host for Xiaomi commands.

### Build from source

Use Python 3, JDK 21, Android SDK Platform 36 and Build Tools 36.0.0. Set `JAVA_HOME` and `ANDROID_HOME`. Obtain Cubism SDK for Java 5 R6 from [Live2D](https://www.live2d.com/en/sdk/download/java/) and copy the proprietary Core library to `vendor/Live2DCubismCore.aar`. Run the four commands above from the repository root. Outputs go to `dist/`. No Gradle or original signing key is required. The first build generates `keys/personal.jks`. Keep a private backup for future updates. A different signing key requires backing up settings and removing the previous installation first.

Core SHA-256: `3f05da57ab855e803000e6353888dd561c47758598c6c0200dcd0109312705f8`

### 资源与许可 / Credits and licensing

[模型和背景 / Model and backgrounds](licenses/官网资源来源.json) · [光环 / Halo](licenses/Kivo光环来源.json) · [SDK licenses](licenses/). Xposed API 82 仅用于编译 / compile-time only. 非官方个人项目，第三方素材与 SDK 权利归各自所有者，遵循各自许可。Unofficial fan project. Third-party assets and SDKs remain subject to their respective owners’ terms. No affiliation with Xiaomi, REDMI, NEXON, Yostar, Live2D or Kivo.
