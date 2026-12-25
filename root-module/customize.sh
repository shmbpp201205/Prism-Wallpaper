#!/system/bin/sh
SKIPUNZIP=0
ui_print "白子与棱光 Live2D 超级壁纸 · 系统预装模式"
ui_print "通过系统预装身份申请 AMBIENT_WALLPAPER 权限。"
[ "$API" -ge 28 ] || abort "需要 Android 9 或更新版本。"
case "$ARCH" in
  arm64|x64) ;;
  *) abort "此版本包含 arm64 与 x86_64 运行库。" ;;
esac
PACKAGE_PATH="$(pm path com.shiroko.wallpaper 2>/dev/null)"
case "$PACKAGE_PATH" in
  *"/data/app/"*)
    abort "检测到普通安装版或数据分区更新。请先手动卸载「白子与棱光 · 超级壁纸」，再安装本模块。"
    ;;
esac
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/service.sh" 0 0 0755
ui_print "重启后进入「设置 → Live2D动态超级壁纸 → 棱光 · Prism」。"
ui_print "系统挂载仅新增本壁纸 APK。"
ui_print "若系统 AOD 不显示，请保留普通锁屏/桌面功能；禁用模块并重启即可移除系统应用。"
