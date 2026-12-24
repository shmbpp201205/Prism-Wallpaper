package com.shiroko.testhost;

import android.os.*;
import android.graphics.drawable.Icon;
import dalvik.system.PathClassLoader;

/** Tests the actual pulled Xiaomi Parcelable readers on a disposable emulator. */
public final class CatalogInteropTest {
    private static final String BASE="com.android.thememanager.settings.superwallpaper.activity.data.";
    public static void main(String[] args)throws Exception{
        if(!"ranchu".equals(android.os.Build.HARDWARE))throw new IllegalStateException("Emulator only");
        ClassLoader parent=ClassLoader.getSystemClassLoader().getParent();
        ClassLoader host=new PathClassLoader(args[0],parent);
        ClassLoader theme=new PathClassLoader(args[1],parent);
        for(boolean preview:new boolean[]{false,true}){
            String type=BASE+(preview?"SuperWallpaperPreviewSummaryData":"SuperWallpaperSummaryData");
            Parcel input=Parcel.obtain(),transport=Parcel.obtain();
            try{
                input.writeInt(1);
                input.writeFloat(.34f);input.writeFloat(.12f);
                input.writeFloat(.65f);input.writeFloat(.60f);
                input.writeString("shiroko");input.writeString("白子 · 超级壁纸");
                input.writeString("Live2D");
                input.writeString("com.shiroko.wallpaper");input.writeString("com.shiroko.wallpaper");
                input.writeParcelable(Icon.createWithResource("com.shiroko.wallpaper",0x7f010001),0);
                input.writeByte((byte)1);input.writeByte((byte)1);input.writeParcelable(null,0);
                if(preview){
                    input.writeParcelable(Icon.createWithResource("com.shiroko.wallpaper",0x7f010001),0);
                    input.writeBundle(new Bundle());
                }
                input.setDataPosition(0);
                Parcelable.Creator<?> hostReader=(Parcelable.Creator<?>)host.loadClass(type).getField("CREATOR").get(null);
                Parcelable object=(Parcelable)hostReader.createFromParcel(input);
                if(input.dataAvail()!=0)throw new AssertionError("Unconsumed host fields");
                object.writeToParcel(transport,0);transport.setDataPosition(0);
                Parcelable.Creator<?> themeReader=(Parcelable.Creator<?>)theme.loadClass(type).getField("CREATOR").get(null);
                Object received=themeReader.createFromParcel(transport);
                if(transport.dataAvail()!=0)throw new AssertionError("Unconsumed theme fields");
                int matches=0;
                Class<?> base=theme.loadClass(BASE+"SuperWallpaperSummaryData");
                for(java.lang.reflect.Field field:base.getDeclaredFields())
                    if(field.getType()==String.class&&"shiroko".equals(field.get(received)))matches++;
                if(matches!=1)throw new AssertionError("Expected exactly one shiroko ID: "+matches);
                System.out.println("PASS real host -> real theme Parcel "+type+"; shiroko ID retained");
            }finally{input.recycle();transport.recycle();}
        }
    }
}
