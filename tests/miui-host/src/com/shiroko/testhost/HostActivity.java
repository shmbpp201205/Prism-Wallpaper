package com.shiroko.testhost;

import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import android.util.Log;

/** Emulator-only host exercising the actual window-to-wallpaper command channel. */
public final class HostActivity extends Activity {
    public void onCreate(Bundle state){
        super.onCreate(state);
        if(!"ranchu".equals(android.os.Build.HARDWARE)
                &&!"goldfish".equals(android.os.Build.HARDWARE))
            throw new IllegalStateException("Disposable emulator only");
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WALLPAPER);
        getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0));
        getWindow().getDecorView().setSystemUiVisibility(4096|1024|512|4|2);
        TextView label=new TextView(this);
        setContentView(label);
        for(ResolveInfo match:getPackageManager().queryIntentServices(
                new Intent("miui.service.wallpaper.SuperWallpaperService"),PackageManager.GET_META_DATA)){
            ServiceInfo service=match.serviceInfo;
            if(!"com.shiroko.wallpaper".equals(service.packageName))continue;
            if(!service.metaData.getBoolean("is_super_wallpaper"))throw new AssertionError("Missing metadata");
            for(String field:new String[]{"banner","preview","aod_small_preview",
                    "lockscreen_small_preview","home_small_preview_0"}){
                int resource=service.metaData.getInt(field);
                if(resource==0)throw new AssertionError("Missing "+field);
                try{
                    if(getPackageManager().getResourcesForApplication(service.applicationInfo)
                        .getDrawable(resource,null)==null)throw new AssertionError(field);
                }catch(PackageManager.NameNotFoundException error){throw new RuntimeException(error);}
            }
            Log.i("ShirokoHost","Discovered "+service.name+" id="+service.metaData.getString("id"));
        }
        sendCommand(getIntent());
    }
    @Override protected void onNewIntent(Intent intent){
        super.onNewIntent(intent);
        setIntent(intent);
        sendCommand(intent);
    }
    private void sendCommand(Intent intent){
        String command=intent.getStringExtra("command");
        if(command!=null)new Handler(getMainLooper()).postDelayed(()->{
            WallpaperManager.getInstance(this).sendWallpaperCommand(getWindow().getDecorView().getWindowToken(),
                command,intent.getIntExtra("x",0),intent.getIntExtra("y",0),0,null);
            Log.i("ShirokoHost","Sent "+command);
        },800);
    }
}
