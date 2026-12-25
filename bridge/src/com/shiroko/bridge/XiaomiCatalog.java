package com.shiroko.bridge;

import android.content.ContentProvider;
import android.content.Context;
import android.content.pm.ServiceInfo;
import android.content.ComponentName;
import android.graphics.drawable.Icon;
import android.os.*;
import java.lang.reflect.Array;
import de.robv.android.xposed.*;

/**
 * Appends our entry to the host's fixed catalogue. Xiaomi's host continues to
 * perform every preview/application operation with its own existing code.
 * No signature, permission or package-identity checks are changed.
 */
final class XiaomiCatalog {
    private static final String PKG="com.shiroko.wallpaper";
    private static final String BASE="com.android.thememanager.settings.superwallpaper.activity.data.";
    static void install(ClassLoader loader){
        try{
            Class<?> provider=XposedHelpers.findClass(
                "com.miui.superwallpaper.SuperWallpaperResourceProvider",loader);
            XposedHelpers.findAndHookMethod(provider,"call",String.class,String.class,Bundle.class,
                new XC_MethodHook(){
                    protected void afterHookedMethod(MethodHookParam hook){
                        if(!"METHOD_GET_SUPER_WALLPAPER_RESOURCE".equals(hook.args[0])
                                ||!"ARG_GET_SUPER_WALLPAPER_ALL_RESOURCE".equals(hook.args[1])
                                ||hook.hasThrowable()||!(hook.getResult() instanceof Bundle))return;
                        try{
                            Context context=((ContentProvider)hook.thisObject).getContext();
                            Bundle original=(Bundle)hook.getResult();
                            Bundle result=new Bundle(original);
                            try {
                                addCard(context,result,loader,"Shirokolive","shirokolive","白子 · 超级壁纸");
                            } catch(android.content.pm.PackageManager.NameNotFoundException old){
                                addCard(context,result,loader,"Shiroko","shiroko","白子 · 超级壁纸");
                            }
                            try {
                                addCard(context,result,loader,"Prism","prism","棱光 · Prism");
                            } catch(android.content.pm.PackageManager.NameNotFoundException old){
                                // The old system module is still mounted until reboot.
                            }
                            hook.setResult(result);
                        }catch(android.content.pm.PackageManager.NameNotFoundException ignored){
                            // Wallpaper uninstalled: keep the official catalogue untouched.
                        }catch(Throwable error){XposedBridge.log("ShirokoCatalog: "+error);}
                    }
                });
            XposedBridge.log("ShirokoCatalog: Xiaomi resource provider attached");
        }catch(Throwable error){XposedBridge.log("ShirokoCatalog unavailable: "+error);}
    }
    private static void addCard(Context context,Bundle bundle,ClassLoader loader,String component,
            String id,String title)throws Exception{
        ServiceInfo info=context.getPackageManager().getServiceInfo(
            new ComponentName(PKG,PKG+".superwallpaper."+component+"SuperWallpaper"),128);
        append(bundle,"result_super_wallpaper_data",false,loader,info,id,title);
        append(bundle,"result_super_wallpaper_preview_data",true,loader,info,id,title);
        android.util.Log.i("ShirokoCatalog","Added "+id+" banner="+info.metaData.getInt("banner"));
    }
    private static void append(Bundle bundle,String key,boolean preview,ClassLoader loader,
            ServiceInfo info,String id,String title)throws Exception{
        Parcelable[] previous=bundle.getParcelableArray(key);
        if(previous==null||previous.length==0)return;
        Class<?> type=Class.forName(BASE+(preview?"SuperWallpaperPreviewSummaryData":
            "SuperWallpaperSummaryData"),true,loader);
        Parcel parcel=Parcel.obtain();
        Parcelable value;
        try{
            // Wire format read from the matching OS3.0.4.0 host.
            parcel.writeInt(1);
            parcel.writeFloat(.34f);parcel.writeFloat(.12f);
            parcel.writeFloat(.65f);parcel.writeFloat(.60f);
            parcel.writeString(id);parcel.writeString(title);
            parcel.writeString("Live2D · 息屏、锁屏与桌面连续过渡");
            parcel.writeString(PKG);parcel.writeString(PKG);
            parcel.writeParcelable(icon(info,"banner"),0);
            parcel.writeByte((byte)1);parcel.writeByte((byte)1);
            // One fixed view: the host does not require a multi-position land object.
            parcel.writeParcelable(null,0);
            if(preview){parcel.writeParcelable(icon(info,"preview"),0);parcel.writeBundle(new Bundle());}
            parcel.setDataPosition(0);
            Parcelable.Creator<?> creator=(Parcelable.Creator<?>)type.getField("CREATOR").get(null);
            value=(Parcelable)creator.createFromParcel(parcel);
            if(parcel.dataAvail()!=0)throw new IllegalStateException("Unexpected Xiaomi parcel format");
        }finally{parcel.recycle();}
        Parcelable[] combined=(Parcelable[])Array.newInstance(type,previous.length+1);
        System.arraycopy(previous,0,combined,0,previous.length);
        combined[previous.length]=value;
        bundle.putParcelableArray(key,combined);
    }
    private static Icon icon(ServiceInfo info,String name){
        int resource=info.metaData.getInt(name);
        if(resource==0)throw new IllegalStateException("Missing "+name);
        return Icon.createWithResource(PKG,resource);
    }
}
