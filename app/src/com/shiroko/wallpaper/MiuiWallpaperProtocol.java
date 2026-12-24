package com.shiroko.wallpaper;

/**
 * Interoperability names verified in the user-supplied Xiaomi Saturn APK.
 * Independent implementation: no Xiaomi executable code is included.
 */
final class MiuiWallpaperProtocol {
    static final String SERVICE_ACTION="miui.service.wallpaper.SuperWallpaperService";
    static final String SCREEN_ON="com.android.systemui.SCREEN_ON";
    static final String AOD_PREVIEW="miui.miwallpaper.action.AOD_PREVIEW";
    static final String LOCK_PREVIEW="miui.miwallpaper.action.LOCK_SCREEN_PREVIEW";
    static final String DESK_PREVIEW="miui.miwallpaper.action.DESK_PREVIEW";
    static final String LAND_CHANGE="miui.miwallpaper.action.LAND_CHANGE";
    static final String AOD_INIT="com.miui.miwallpaper.aod_init_positon";
    static int mode(String action) {
        if("action_desk".equals(action)||"action_force_desk".equals(action)
                ||"action_desk_preview".equals(action)||"action_land".equals(action))return SceneState.HOME;
        if("action_lock".equals(action)||"action_force_lock".equals(action))return SceneState.LOCK;
        if("action_aod".equals(action)||"action_force_aod".equals(action))return SceneState.AMBIENT;
        return -1;
    }
    static boolean immediate(String action) {
        return action!=null&&(action.startsWith("action_force_")||"action_desk_preview".equals(action));
    }
    static int previewMode(String action) {
        if(AOD_PREVIEW.equals(action))return SceneState.AMBIENT;
        if(LOCK_PREVIEW.equals(action))return SceneState.LOCK;
        if(DESK_PREVIEW.equals(action)||LAND_CHANGE.equals(action))return SceneState.HOME;
        return -1;
    }
}
