package com.shiroko.bridge;

import android.app.AndroidAppHelper;
import android.app.Application;
import android.app.WallpaperInfo;
import android.app.WallpaperManager;
import android.content.Context;
import android.content.pm.PackageManager;
import java.util.HashSet;
import java.util.Set;
import de.robv.android.xposed.*;

/**
 * Extends the AOD UI's package-prefix eligibility to this one wallpaper.
 * Platform supportsAmbientMode and the real AMBIENT_WALLPAPER permission must
 * already be satisfied. Neither Android permission nor signature checks change.
 */
final class AodCompatibility {
    private static final String TYPE="com.miui.aod.util.WallPaperUtils";
    private static final String PKG="com.shiroko.wallpaper";
    private static final Set<Class<?>> attached=new HashSet<>();
    private static XC_MethodHook.Unhook watcher;
    private static volatile boolean eligible, linked;
    private static boolean isWallpaper(String service){
        String prefix=PKG+".superwallpaper.";
        return (prefix+"ShirokoSuperWallpaper").equals(service)
            || (prefix+"ShirokoliveSuperWallpaper").equals(service)
            || (prefix+"PrismSuperWallpaper").equals(service);
    }
    private static boolean enabled(){return eligible && linked && !AmbientLayout.side;}

    // Only the SystemUI-hosted AOD plugin. Keep the wallpaper path active
    // but let Xiaomi's LinkageClock own layout, burn-in movement and time.
    private static void installClock(ClassLoader loader){
        String base="com.miui.aod.";
        Class<?> style=XposedHelpers.findClass(base+"AODStyleController",loader);
        Class<?> position=XposedHelpers.findClass(base+"AODUpdatePositionController",loader);
        Class<?> utils=XposedHelpers.findClass(base+"Utils",loader);
        Class<?> linkage=XposedHelpers.findClass(base+"category.LinkageClockCategoryInfo",loader);
        Class<?> normal=XposedHelpers.findClass(base+"category.SuperWallpaperCategoryInfo",loader);
        AmbientLayout.connect(AndroidAppHelper.currentApplication());
        XposedHelpers.findAndHookMethod(position,"supportWallpaperChangeInitPosition",new XC_MethodHook(){
            protected void afterHookedMethod(MethodHookParam p){
                if(eligible&&!p.hasThrowable())p.setResult(false);
            }
        });
        XposedHelpers.findAndHookMethod(position,"initParams",Context.class,int.class,new XC_MethodHook(){
            protected void beforeHookedMethod(MethodHookParam p){
                if(enabled()&&Integer.valueOf(2).equals(p.args[1]))p.args[1]=3;
            }
        });
        XposedHelpers.findAndHookMethod(utils,"isUsingLinkageStyle",Context.class,new XC_MethodHook(){
            protected void afterHookedMethod(MethodHookParam p){
                if(enabled()&&!p.hasThrowable())p.setResult(true);
            }
        });
        XposedHelpers.findAndHookMethod(style,"getStyleInfo",Context.class,new XC_MethodHook(){
            protected void afterHookedMethod(MethodHookParam p){
                if(!eligible||p.hasThrowable()||!normal.isInstance(p.getResult()))return;
                try{
                    if(AmbientLayout.side){
                        linked=false;
                        AmbientLayout.configure(p.getResult(),true);
                        return;
                    }
                    Object value=XposedHelpers.callStaticMethod(style,"getStyleInfo",p.args[0],"Linkage");
                    if(linkage.isInstance(value)){
                        AmbientLayout.configure(value,false);
                        p.setResult(value);
                        if(!linked)XposedBridge.log("ShirokoAod: native LinkageClock selected");
                        linked=true;
                    }
                }catch(Throwable t){XposedBridge.log("ShirokoAod clock: "+t);}
            }
        });
        AmbientLayout.install(loader,position,()->eligible);
    }
    static synchronized void install(ClassLoader loader,boolean watchPlugin){
        try{
            Class<?> type=XposedHelpers.findClassIfExists(TYPE,loader);
            if(type!=null){attach(type);return;}
            if(!watchPlugin||watcher!=null)return;
            watcher=XposedHelpers.findAndHookMethod(ClassLoader.class,"loadClass",
                String.class,boolean.class,new XC_MethodHook(){
                    protected void afterHookedMethod(MethodHookParam hook){
                        if(!TYPE.equals(hook.args[0])||hook.hasThrowable()
                                ||!(hook.getResult() instanceof Class))return;
                        try{
                            attach((Class<?>)hook.getResult());
                            synchronized(AodCompatibility.class){
                                if(watcher!=null){watcher.unhook();watcher=null;}
                            }
                        }catch(Throwable error){XposedBridge.log("ShirokoAod: "+error);}
                    }
                });
            XposedBridge.log("ShirokoAod: awaiting Xiaomi AOD plugin class");
        }catch(Throwable error){XposedBridge.log("ShirokoAod unavailable: "+error);}
    }
    private static synchronized void attach(Class<?> type){
        if(attached.contains(type))return;
        XposedHelpers.findAndHookMethod(type,"updateWallpaperSupportsAmbientModeState",
            new XC_MethodHook(){
                protected void afterHookedMethod(MethodHookParam hook){
                    eligible=false;
                    linked=false;
                    if(hook.hasThrowable())return;
                    try{
                        Application app=AndroidAppHelper.currentApplication();
                        if(app==null)return;
                        WallpaperInfo info=WallpaperManager.getInstance(app).getWallpaperInfo();
                        if(info==null||!PKG.equals(info.getPackageName())
                                ||!isWallpaper(info.getServiceName()))
                            return;
                        if(!Boolean.TRUE.equals(XposedHelpers.callMethod(info,"supportsAmbientMode"))
                                ||app.getPackageManager().checkPermission(
                                    "android.permission.AMBIENT_WALLPAPER",PKG)
                                    !=PackageManager.PERMISSION_GRANTED)return;
                        XposedHelpers.setStaticBooleanField(type,"mWallpaperSupportsAmbientMode",true);
                        eligible=true;
                        XposedBridge.log("ShirokoAod: eligible own wallpaper; native ambient permission granted");
                    }catch(Throwable error){XposedBridge.log("ShirokoAod: "+error);}
                }
            });
        attached.add(type);
        if("com.android.systemui".equals(AndroidAppHelper.currentPackageName())){
            try{installClock(type.getClassLoader());}
            catch(Throwable error){XposedBridge.log("ShirokoAod clock unavailable: "+error);}
        }
        XposedBridge.log("ShirokoAod: attached Xiaomi AOD eligibility extension");
    }
}
