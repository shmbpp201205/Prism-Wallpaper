package com.shiroko.testhost;

import android.os.*;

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
            Parcel transport=Parcel.obtain();
            try{
                Class<?> card=host.loadClass(type);
                Bundle data=new Bundle();
                data.putParcelableArray("cards",(Parcelable[])java.lang.reflect.Array.newInstance(card,1));
                java.lang.reflect.Method append=Class.forName("com.shiroko.bridge.XiaomiCatalog").getDeclaredMethod(
                    "append",Bundle.class,String.class,boolean.class,ClassLoader.class,
                    android.content.pm.ServiceInfo.class,String.class,String.class);
                append.setAccessible(true);
                String[] ids={"shirokolive","prism"};
                for(String id:ids){
                    android.content.pm.ServiceInfo info=new android.content.pm.ServiceInfo();
                    info.metaData=new Bundle();info.metaData.putInt("banner",0x7f010001);info.metaData.putInt("preview",0x7f010002);
                    append.invoke(null,data,"cards",preview,host,info,id,id.equals("prism")?"棱光 · Prism":"白子 · 超级壁纸");
                }
                Parcelable[] cards=data.getParcelableArray("cards");
                if(cards.length!=3||cards[0]!=null)throw new AssertionError("Original slot lost");
                for(int i=1;i<cards.length;i++){
                String expected=ids[i-1];
                transport.setDataSize(0);transport.setDataPosition(0);
                cards[i].writeToParcel(transport,0);transport.setDataPosition(0);
                Parcelable.Creator<?> themeReader=(Parcelable.Creator<?>)theme.loadClass(type).getField("CREATOR").get(null);
                Object received=themeReader.createFromParcel(transport);
                if(transport.dataAvail()!=0)throw new AssertionError("Unconsumed theme fields");
                int matches=0;
                Class<?> base=theme.loadClass(BASE+"SuperWallpaperSummaryData");
                for(java.lang.reflect.Field field:base.getDeclaredFields())
                    if(field.getType()==String.class&&expected.equals(field.get(received)))matches++;
                if(matches!=1)throw new AssertionError("Expected exactly one wallpaper ID: "+matches);
                System.out.println("PASS real host -> real theme Parcel "+type+"; "+expected+" ID retained");
                }
            }finally{transport.recycle();}
        }
    }
}
