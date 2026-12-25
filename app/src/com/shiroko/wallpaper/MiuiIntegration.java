package com.shiroko.wallpaper;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import org.json.JSONObject;

/** Only routes and extras observed in the supplied official APK. */
final class MiuiIntegration {
    static boolean isXiaomi() {
        return "Xiaomi".equalsIgnoreCase(Build.MANUFACTURER)
            ||"Redmi".equalsIgnoreCase(Build.BRAND)||"POCO".equalsIgnoreCase(Build.BRAND);
    }
    static boolean openWallpaperPicker(Activity activity) {
        Intent superWallpaper=new Intent().setClassName("com.android.thememanager",
            "com.android.thememanager.superwallpaper.activity.UnitySuperWallpaperDetailActivity");
        superWallpaper.putExtra("id","shirokolive");
        superWallpaper.putExtra("package_name",activity.getPackageName());
        superWallpaper.putExtra("desk_position_count",1);
        superWallpaper.putExtra("clock_position_x",.34f);
        superWallpaper.putExtra("clock_position_y",.12f);
        superWallpaper.putExtra("dual_clock_position_x_anchor_right",.65f);
        superWallpaper.putExtra("dual_clock_position_y",.60f);
        if(start(activity,superWallpaper))return true;
        Intent picker=new Intent("miui.intent.action.WALLPAPER_PICKER_PAGE")
            .setPackage("com.android.thememanager");
        if(start(activity,picker))return true;
        Intent settings=new Intent().setClassName("com.android.thememanager",
            "com.android.thememanager.settings.WallpaperSettingsActivity");
        return start(activity,settings);
    }
    static boolean openSuperWallpaperList(Activity activity){
        return start(activity,new Intent().setClassName("com.android.thememanager",
            "com.android.thememanager.activity.SuperWallpaperListActivity"));
    }
    static boolean openAodPicker(Activity activity) {
        Intent intent=new Intent("miui.aod.action.router").setPackage("com.miui.aod");
        intent.putExtra("intent_target","style_select");
        intent.putExtra("page_source","wallpaper");
        intent.putExtra("state",true);
        intent.putExtra("super_wallpaper_bean",clockDescription());
        return start(activity,intent);
    }
    static String clockDescription() {
        JSONObject clock=new JSONObject();
        try {
            clock.put("name","super_wallpaper");
            clock.put("clock_position_x",.34);
            clock.put("clock_position_y",.12);
            clock.put("dual_clock_position_x_anchor_right",.65);
            clock.put("dual_clock_position_y",.60);
        } catch(org.json.JSONException ignored) {}
        return clock.toString();
    }
    static boolean start(Activity activity,Intent intent) {
        try{activity.startActivity(intent);return true;}
        catch(ActivityNotFoundException|SecurityException ignored){return false;}
    }
}
