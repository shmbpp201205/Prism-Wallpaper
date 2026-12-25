package com.shiroko.wallpaper;

import android.app.KeyguardManager;
import android.app.WallpaperColors;
import android.content.*;
import android.graphics.Color;
import android.hardware.*;
import android.os.*;
import android.service.wallpaper.WallpaperService;
import android.util.Log;
import android.view.*;
import java.io.FileDescriptor;
import java.io.PrintWriter;
import java.util.ArrayList;

public class ShirokoWallpaperService extends WallpaperService {
    static final String BRIDGE_ACTION="com.shiroko.wallpaper.STATE";
    static final String SYNC="com.shiroko.wallpaper.AOD_QUERY", OFFSET="com.shiroko.wallpaper.AOD_POSITION";
    // Legacy shared wallpaper reads activePrism. Native cards pin each engine independently.
    protected int sceneOverride(){return -1;}
    protected boolean previewOnly(){return false;}
    private Options options(){
        int scene=sceneOverride();
        return scene<0?new Options(this):new Options(this,scene==1);
    }
    private void publish(){
        if(Build.VERSION.SDK_INT<34||previewOnly())return;
        Options o=options();
        Intent config=new Intent("com.shiroko.wallpaper.AOD_CONFIG").setPackage("com.android.systemui")
            .addFlags(Intent.FLAG_RECEIVER_FOREGROUND).putExtra("side",o.side).putExtra("prism",o.prism)
            .putExtra("move",o.drift).putExtra("icons",o.icons);
        sendBroadcast(config,null,android.app.BroadcastOptions.makeBasic().setShareIdentityEnabled(true).toBundle());
    }
    private final ArrayList<ShirokoEngine> engines=new ArrayList<>();
    @Override public Engine onCreateEngine() {
        ShirokoEngine engine=new ShirokoEngine();engines.add(engine);return engine;
    }
    @Override protected void dump(FileDescriptor fd,PrintWriter writer,String[] args) {
        writer.println("Super Wallpaper 1.5.5 / Xiaomi protocol / scene="+(options().prism?"prism":"shiroko")+" softUnlock="+options().softUnlock+" previewOnly="+previewOnly());
        for(ShirokoEngine engine:engines){
            writer.println(RenderHub.get(this).diagnostics(engine.target));
            writer.println("aodSide="+options().side+" lastShift="+engine.shift);
            writer.println("miuiMode="+engine.miuiMode+" lastCommand="+engine.lastCommand
                +" ambientCallbacks="+engine.ambientCallbacks);
        }
    }
    final class ShirokoEngine extends Engine implements SensorEventListener,
            android.content.SharedPreferences.OnSharedPreferenceChangeListener {
        private final Handler main=new Handler(Looper.getMainLooper());
        private RenderHub hub;
        private RenderHub.Target target;
        private boolean visible,ambient,sensorRegistered,receiverRegistered;
        private long bridgeUntil;
        private int bridgeMode=-1;
        private int lastMode=-1;
        private int miuiMode=-1, ambientCallbacks, aodPosition;
        private String lastCommand="none";
        private SensorManager sensors;
        private Sensor gravity;
        private float shift;
        private float baselineX,baselineY;
        private boolean baseline;
        private final Runnable poll=new Runnable(){public void run(){
            if(!visible||ambient||miuiMode==SceneState.AMBIENT)return;
            update(false);main.postDelayed(this,400);
        }};
        private final BroadcastReceiver receiver=new BroadcastReceiver(){
            @Override public void onReceive(Context context,Intent intent) {
                String action=intent.getAction();
                if(SYNC.equals(action)||OFFSET.equals(action)){
                    if(Build.VERSION.SDK_INT<34||isPreview()||previewOnly()||!"com.android.systemui".equals(getSentFromPackage()))return;
                    if(SYNC.equals(action)){publish();return;}
                    float value=intent.getFloatExtra("shift",0);
                    if(!Float.isFinite(value)||Math.abs(value)>.15f)return;
                    shift=value;
                    if(ambient&&options().side)hub.ambientOffset(target,0,shift);
                    return;
                }
                int preview=MiuiWallpaperProtocol.previewMode(action);
                if(preview>=0){
                    if(!isPreview())miuiCommand(
                        preview==SceneState.HOME||intent.getBooleanExtra("isPreview",false)?preview:SceneState.HOME,
                        true,action);
                    return;
                }
                if(Intent.ACTION_SCREEN_ON.equals(action)||Intent.ACTION_SCREEN_OFF.equals(action)
                        ||MiuiWallpaperProtocol.SCREEN_ON.equals(action)||Intent.ACTION_USER_PRESENT.equals(action)){
                    miuiMode=-1;
                    if(!Intent.ACTION_SCREEN_OFF.equals(action))ambient=false;
                }
                if(BRIDGE_ACTION.equals(action)) {
                    String state=intent.getStringExtra("state");
                    if("unlock".equals(state)){bridgeMode=SceneState.HOME;bridgeUntil=SystemClock.uptimeMillis()+1400;}
                    else if("lock".equals(state)){bridgeMode=SceneState.LOCK;bridgeUntil=SystemClock.uptimeMillis()+600;}
                    Log.i("Shiroko","Optional bridge event "+state);
                }
                if(Intent.ACTION_SCREEN_OFF.equals(action)&&target!=null)target.interactive=false;
                update(false);
                restartPoll();
            }
        };
        @Override public void onCreate(SurfaceHolder holder) {
            super.onCreate(holder);hub=RenderHub.get(ShirokoWallpaperService.this);
            setTouchEventsEnabled(true);setOffsetNotificationsEnabled(true);
            sensors=(SensorManager)getSystemService(SENSOR_SERVICE);
            gravity=sensors.getDefaultSensor(Sensor.TYPE_GRAVITY);
            IntentFilter filter=new IntentFilter();
            for(String action:new String[]{Intent.ACTION_SCREEN_ON,Intent.ACTION_SCREEN_OFF,
                    Intent.ACTION_USER_PRESENT,PowerManager.ACTION_POWER_SAVE_MODE_CHANGED,
                    Intent.ACTION_TIME_CHANGED,Intent.ACTION_TIMEZONE_CHANGED,BRIDGE_ACTION,SYNC,OFFSET,
                    MiuiWallpaperProtocol.SCREEN_ON,MiuiWallpaperProtocol.AOD_PREVIEW,
                    MiuiWallpaperProtocol.LOCK_PREVIEW,MiuiWallpaperProtocol.DESK_PREVIEW,
                    MiuiWallpaperProtocol.LAND_CHANGE})filter.addAction(action);
            if(Build.VERSION.SDK_INT>=33)registerReceiver(receiver,filter,Context.RECEIVER_EXPORTED);
            else registerReceiver(receiver,filter);
            receiverRegistered=true;
            if(!isPreview())publish();
            Options.prefs(ShirokoWallpaperService.this).registerOnSharedPreferenceChangeListener(this);
            createDeviceProtectedStorageContext().getSharedPreferences("prism",0).registerOnSharedPreferenceChangeListener(this);
        }
        @Override public void onSurfaceChanged(SurfaceHolder holder,int format,int width,int height) {
            super.onSurfaceChanged(holder,format,width,height);
            if(target==null)target=hub.attach(holder.getSurface(),width,height,sceneOverride());
            else {target.width=width;target.height=height;}
            target.visible=visible;update(true);
        }
        @Override public void onSurfaceRedrawNeeded(SurfaceHolder holder) {
            if(target!=null)hub.signal(target);
        }
        @Override public void onSurfaceDestroyed(SurfaceHolder holder) {
            hub.detach(target);target=null;super.onSurfaceDestroyed(holder);
        }
        @Override public void onVisibilityChanged(boolean visibleNow) {
            visible=visibleNow;
            if(target!=null)target.visible=visible;
            if(target!=null)hub.signal(target);
            main.removeCallbacks(poll);
            update(false);
            restartPoll();
        }
        // Android declares this as a system callback; the public JVM method is intentional.
        public void onAmbientModeChanged(boolean inAmbientMode,long duration) {
            ambientCallbacks++;
            ambient=inAmbientMode;miuiMode=inAmbientMode?SceneState.AMBIENT:-1;
            if(inAmbientMode){
                shift=0; // Xiaomi starts each new clock panel at the central step.
                aodPosition=(aodPosition+1)%3;
                Options o=options();
                hub.ambientOffset(target,0,!o.drift?0:o.side?shift:(aodPosition-1)*.035f);
                Intent init=new Intent(MiuiWallpaperProtocol.AOD_INIT).setPackage("com.android.systemui");
                int h=target==null?getResources().getDisplayMetrics().heightPixels:target.height;
                init.putExtra("aod_position",Math.round(h*.36f));
                sendBroadcast(init);
            }
            update(inAmbientMode&&duration==0);restartPoll();
        }
        @Override public void onWallpaperFlagsChanged(int flags) { update(false); }
        @Override public void onZoomChanged(float zoom) { hub.zoom(target,zoom); }
        @Override public void onOffsetsChanged(float x,float y,float xs,float ys,int xp,int yp) {
            hub.page(target,x);
        }
        @Override public void onTouchEvent(MotionEvent event) {
            if(event.getActionMasked()==MotionEvent.ACTION_UP)hub.tap(target);
        }
        @Override public Bundle onCommand(String action,int x,int y,int z,Bundle extras,boolean result) {
            int mode=MiuiWallpaperProtocol.mode(action);
            if(mode>=0){
                if(!"action_desk_preview".equals(action)||isPreview())
                    miuiCommand(mode,MiuiWallpaperProtocol.immediate(action),action);
                return null;
            }
            if("action_aod_offset".equals(action)&&target!=null){
                if(options().side)return null;
                lastCommand=action;
                hub.ambientOffset(target,x/(float)Math.max(1,target.width),y/(float)Math.max(1,target.height));
                return null;
            }
            if("action_open_folder".equals(action)){hub.zoom(target,1);return null;}
            if("action_close_folder".equals(action)){hub.zoom(target,0);return null;}
            if("action_change_focus".equals(action)){
                if(extras!=null&&extras.getBoolean("focused",false))hub.signal(target);
                return null;
            }
            if("android.wallpaper.tap".equals(action))hub.tap(target);
            return null;
        }
        private void miuiCommand(int mode,boolean immediate,String command){
            miuiMode=mode;ambient=mode==SceneState.AMBIENT;lastCommand=command;
            Log.i("Shiroko","Xiaomi command "+command+" mode="+mode+" preview="+isPreview());
            update(immediate);restartPoll();
        }
        private void restartPoll(){
            main.removeCallbacks(poll);
            if(visible&&!ambient&&miuiMode!=SceneState.AMBIENT)main.postDelayed(poll,400);
        }
        @Override public WallpaperColors onComputeColors() {
            boolean night=options().night();
            return new WallpaperColors(Color.valueOf(night?0xff172a3b:0xfff6f7f8),
                Color.valueOf(0xff68ded8),Color.valueOf(0xff67718c),night?0:WallpaperColors.HINT_SUPPORTS_DARK_TEXT);
        }
        private void update(boolean immediate) {
            PowerManager power=(PowerManager)getSystemService(POWER_SERVICE);
            boolean interactive=power.isInteractive();
            KeyguardManager keyguard=(KeyguardManager)getSystemService(KEYGUARD_SERVICE);
            Options options=options();
            int mode=ambient?SceneState.AMBIENT:
                (!isPreview()&&!previewOnly()&&options.followSystem&&keyguard.isKeyguardLocked()?SceneState.LOCK:SceneState.HOME);
            if(miuiMode>=0)mode=miuiMode;
            if(miuiMode<0&&!ambient&&options.followSystem&&SystemClock.uptimeMillis()<bridgeUntil)mode=bridgeMode;
            if(target!=null) {
                boolean powerChanged=target.interactive!=interactive||target.saver!=power.isPowerSaveMode();
                target.visible=visible;target.interactive=interactive;target.saver=power.isPowerSaveMode();
                if(lastMode!=mode||immediate){
                    hub.refresh(target,mode,immediate);lastMode=mode;
                    Log.i("Shiroko","State "+mode+" interactive="+interactive+" preview="+isPreview());
                } else if(powerChanged)hub.signal(target);
            }
            boolean need=visible&&interactive&&options.parallax&&gravity!=null;
            if(need&&!sensorRegistered){baseline=false;sensors.registerListener(this,gravity,SensorManager.SENSOR_DELAY_UI);sensorRegistered=true;}
            if(!need&&sensorRegistered){sensors.unregisterListener(this);sensorRegistered=false;}
        }
        @Override public void onSensorChanged(SensorEvent event) {
            if(target==null)return;
            float x=event.values[0]/9.81f,y=event.values[1]/9.81f;
            if(!baseline){baselineX=x;baselineY=y;baseline=true;}
            target.tiltX=(x-baselineX)*1.3f;target.tiltY=(y-baselineY)*1.3f;
        }
        @Override public void onAccuracyChanged(Sensor sensor,int accuracy) {}
        @Override public void onSharedPreferenceChanged(SharedPreferences p,String key) {
            if(key!=null&&(key.startsWith("aod")||key.equals("activePrism"))&&!isPreview()){
                shift=0;publish();
            }
            hub.settingsChanged();update(false);
            if("theme".equals(key))notifyColorsChanged();
        }
        @Override public void onDestroy() {
            main.removeCallbacksAndMessages(null);sensors.unregisterListener(this);
            if(receiverRegistered)unregisterReceiver(receiver);
            Options.prefs(ShirokoWallpaperService.this).unregisterOnSharedPreferenceChangeListener(this);
            createDeviceProtectedStorageContext().getSharedPreferences("prism",0).unregisterOnSharedPreferenceChangeListener(this);
            hub.detach(target);target=null;engines.remove(this);super.onDestroy();
        }
    }
}
