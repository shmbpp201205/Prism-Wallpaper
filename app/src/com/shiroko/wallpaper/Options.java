package com.shiroko.wallpaper;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.Calendar;

final class Options {
    final int fps; final boolean prism; final String title,credit;
    final float scale, vertical;
    final boolean parallax, followSystem, side, drift, icons, softUnlock;
    final int theme;
    private long checkedMinute=-1;
    private boolean cachedNight;

    static SharedPreferences prefs(Context context) {
        // Wallpaper engines also start before the first unlock after a reboot.
        Context device=context.createDeviceProtectedStorageContext();
        SharedPreferences preferences=device.getSharedPreferences("wallpaper",Context.MODE_PRIVATE);
        if(!preferences.getBoolean("deviceStorageReady",false)
                &&context.getSystemService(android.os.UserManager.class).isUserUnlocked()){
            device.moveSharedPreferencesFrom(context,"wallpaper");
            preferences=device.getSharedPreferences("wallpaper",Context.MODE_PRIVATE);
            preferences.edit().putBoolean("deviceStorageReady",true).apply();
        }
        return preferences;
    }
    Options(Context context){this(context,prefs(context).getBoolean("activePrism",false));}
    Options(Context context,boolean selected){
        prism=selected;
        SharedPreferences p=selected?context.createDeviceProtectedStorageContext().getSharedPreferences("prism",0):prefs(context);
        title=p.getString("title","Distorted Fate");credit=p.getString("credit","Sakuzyo");
        side=p.getBoolean("aodSide",selected);
        drift=p.getBoolean("aodMove",true);
        icons=p.getBoolean("aodIcons",true);
        softUnlock=prism && p.getBoolean("softUnlock",true);
        fps = p.getInt("fps", 30);
        scale = Math.max(.65f, Math.min(1.25f, p.getInt("scale", 100) / 100f));
        vertical = Math.max(-.25f, Math.min(.25f, p.getInt("vertical", 0) / 100f));
        parallax = p.getBoolean("parallax", true);
        followSystem = prism || p.getBoolean("followSystem", true);
        theme = p.getInt("theme", 0);
    }
    boolean night() {
        if (theme != 0) return theme == 2;
        long minute=System.currentTimeMillis()/60000;
        if(minute==checkedMinute)return cachedNight;
        int hour = Calendar.getInstance().get(Calendar.HOUR_OF_DAY);
        checkedMinute=minute;cachedNight=hour >= 19 || hour < 7;
        return cachedNight;
    }
}
