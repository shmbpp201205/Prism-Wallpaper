package com.shiroko.bridge;

import android.app.Application;
import android.content.Intent;
import android.os.SystemClock;
import java.lang.reflect.Method;
import android.app.AndroidAppHelper;
import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.XposedHelpers;
import de.robv.android.xposed.callbacks.XC_LoadPackage;

/**
 * Xiaomi catalog and ambient UI compatibility, plus passive keyguard events.
 * Missing OEM methods leave normal Android wallpaper behavior in use.
 */
public final class TransitionBridge implements IXposedHookLoadPackage {
    private static long previous;
    private static String previousState="";
    @Override public void handleLoadPackage(XC_LoadPackage.LoadPackageParam load) {
        if("com.android.settings".equals(load.packageName)){
            if(load.packageName.equals(load.processName))SettingsEntry.install(load.classLoader);
            return;
        }
        if("com.miui.miwallpaper".equals(load.packageName)){
            XiaomiCatalog.install(load.classLoader);return;
        }
        if("com.miui.aod".equals(load.packageName)){
            AodCompatibility.install(load.classLoader,false);return;
        }
        if(!"com.android.systemui".equals(load.packageName))return;
        AodCompatibility.install(load.classLoader,true);
        int installed=0;
        installed+=hook(load.classLoader,
            "com.android.systemui.statusbar.policy.KeyguardStateControllerImpl",
            "notifyKeyguardState",new XC_MethodHook(){
                @Override protected void afterHookedMethod(MethodHookParam p){
                    if(p.args.length>0&&p.args[0] instanceof Boolean)send((Boolean)p.args[0]?"lock":"unlock");
                }});
        installed+=hook(load.classLoader,
            "com.android.systemui.statusbar.policy.KeyguardStateControllerImpl",
            "notifyKeyguardGoingAway",new XC_MethodHook(){
                @Override protected void beforeHookedMethod(MethodHookParam p){
                    if(p.args.length>0&&Boolean.TRUE.equals(p.args[0]))send("unlock");
                }});
        installed+=hook(load.classLoader,
            "com.android.systemui.keyguard.KeyguardViewMediator","handleKeyguardDone",
            new XC_MethodHook(){@Override protected void afterHookedMethod(MethodHookParam p){send("unlock");}});
        installed+=hook(load.classLoader,
            "com.android.systemui.keyguard.KeyguardViewMediator","onStartedGoingToSleep",
            new XC_MethodHook(){@Override protected void afterHookedMethod(MethodHookParam p){send("lock");}});
        XposedBridge.log("ShirokoBridge: installed "+installed+" passive event hooks");
    }
    private static int hook(ClassLoader loader,String name,String method,XC_MethodHook callback) {
        try {
            Class<?> type=XposedHelpers.findClassIfExists(name,loader);
            if(type==null)return 0;
            int count=0;
            for(Method candidate:type.getDeclaredMethods()) {
                if(candidate.getName().equals(method)){
                    XposedBridge.hookMethod(candidate,callback);count++;
                }
            }
            return count;
        }catch(Throwable ignored){return 0;}
    }
    private static synchronized void send(String state) {
        try {
            long now=SystemClock.uptimeMillis();
            if(state.equals(previousState)&&now-previous<120)return;
            Application app=AndroidAppHelper.currentApplication();
            if(app==null)return;
            app.sendBroadcast(new Intent("com.shiroko.wallpaper.STATE")
                .setPackage("com.shiroko.wallpaper").putExtra("state",state));
            previous=now;previousState=state;
        }catch(Throwable ignored){
            // The SystemUI method must always continue unchanged.
        }
    }
}
