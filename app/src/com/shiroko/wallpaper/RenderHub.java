package com.shiroko.wallpaper;

import android.content.Context;
import android.opengl.*;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.SystemClock;
import android.util.Log;
import android.view.Surface;
import java.util.ArrayList;
import java.util.List;
import com.live2d.sdk.cubism.framework.CubismFramework;
import com.live2d.sdk.cubism.framework.CubismFrameworkConfig;
import com.live2d.sdk.cubism.framework.rendering.android.CubismRendererAndroid;

/**
 * One GL thread/context for wallpaper engines and in-app preview.
 * Shared shader objects therefore remain valid when both are visible.
 */
final class RenderHub {
    static final class Target {
        final SceneState state = new SceneState();
        volatile boolean visible, interactive = true, saver, removed;
        volatile float tiltX, tiltY;
        volatile int width, height;
        volatile String error = "";
        int requestedMode = SceneState.LOCK;
        EGLSurface surface = EGL14.EGL_NO_SURFACE;
        SceneRenderer scene; volatile int override=-1; Options local;
        long previous, due;
        boolean dirty = true;
        String stats = "not drawn";
        Surface nativeSurface;
        int recoveries;
    }
    private static RenderHub instance;
    static synchronized RenderHub get(Context context) {
        if (instance == null) instance = new RenderHub(context.getApplicationContext());
        return instance;
    }
    private final Context context;
    private final Handler handler;
    private final List<Target> targets = new ArrayList<>();
    private EGLDisplay display = EGL14.EGL_NO_DISPLAY;
    private EGLContext glContext = EGL14.EGL_NO_CONTEXT;
    private EGLSurface parking = EGL14.EGL_NO_SURFACE;
    private EGLConfig config;
    private Options options;
    private boolean scheduled;

    private RenderHub(Context context) {
        this.context=context; options=new Options(context);
        HandlerThread thread=new HandlerThread("ShirokoGL",android.os.Process.THREAD_PRIORITY_DISPLAY);
        thread.start(); handler=new Handler(thread.getLooper());
    }
    Target attach(Surface surface,int w,int h,int sceneOverride) {
        Target target=new Target(); target.width=w; target.height=h;
        target.override=sceneOverride;target.nativeSurface=surface;
        handler.post(()->{
            if (target.removed || !surface.isValid()) return;
            try {
                initialize();
                target.surface=EGL14.eglCreateWindowSurface(display,config,surface,new int[]{EGL14.EGL_NONE},0);
                if(target.surface==EGL14.EGL_NO_SURFACE)throw new IllegalStateException("eglCreateWindowSurface");
                targets.add(target); wake();
            } catch(Throwable error) { fail(target,error); }
        });
        return target;
    }
    void detach(Target target) {
        if(target==null)return;
        target.removed=true;
        handler.post(()->{
            targets.remove(target);
            if (display==EGL14.EGL_NO_DISPLAY)return;
            EGL14.eglMakeCurrent(display,parking,parking,glContext);
            if(target.scene!=null){target.scene.close();target.scene=null;}
            if(target.surface!=EGL14.EGL_NO_SURFACE)EGL14.eglDestroySurface(display,target.surface);
            target.surface=EGL14.EGL_NO_SURFACE;
        });
    }
    void releasePreview(Target target){
        detach(target);handler.post(target.nativeSurface::release);
    }
    void refresh(Target target,int mode,boolean immediate) {
        if(target==null)return;
        handler.post(()->{
            if(target.removed)return;
            target.requestedMode=mode;target.state.setMode(mode,immediate);
            target.dirty=true;target.previous=0;target.due=0;wake();
        });
    }
    void signal(Target target) {
        if(target==null)return;
        handler.post(()->{
            if(target.removed)return;
            target.dirty=true;target.due=0;
            if(!target.visible)target.previous=0;
            wake();
        });
    }
    void page(Target target,float page) {
        if(target!=null)handler.post(()->{target.state.page=page;target.dirty=true;wake();});
    }
    void zoom(Target target,float zoom) {
        if(target!=null)handler.post(()->{target.state.zoom=zoom;target.dirty=true;wake();});
    }
    void tap(Target target) {
        if(target!=null)handler.post(()->{target.state.tap=1;target.dirty=true;wake();});
    }
    void ambientOffset(Target target,float x,float y) {
        if(target!=null)handler.post(()->{
            target.state.ambientX=SceneState.clamp(x,-.15f,.15f);
            target.state.ambientY=SceneState.clamp(y,-.15f,.15f);
            target.dirty=true;target.due=0;wake();
        });
    }
    void settingsChanged() {
        handler.post(()->{
            options=new Options(context);
            for(Target target:targets){target.local=null;target.dirty=true;target.due=0;}
            wake();
        });
    }
    private void initialize() {
        if(display!=EGL14.EGL_NO_DISPLAY)return;
        display=EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY);
        int[] version=new int[2];
        if(!EGL14.eglInitialize(display,version,0,version,1))throw new IllegalStateException("eglInitialize");
        int[] attributes={EGL14.EGL_RENDERABLE_TYPE,EGL14.EGL_OPENGL_ES2_BIT,
            EGL14.EGL_SURFACE_TYPE,EGL14.EGL_WINDOW_BIT|EGL14.EGL_PBUFFER_BIT,
            EGL14.EGL_RED_SIZE,8,EGL14.EGL_GREEN_SIZE,8,EGL14.EGL_BLUE_SIZE,8,
            EGL14.EGL_ALPHA_SIZE,8,EGL14.EGL_DEPTH_SIZE,16,EGL14.EGL_NONE};
        EGLConfig[] configs=new EGLConfig[1];int[] count=new int[1];
        EGL14.eglChooseConfig(display,attributes,0,configs,0,1,count,0);
        if(count[0]==0)throw new IllegalStateException("No GLES2 config");
        config=configs[0];
        glContext=EGL14.eglCreateContext(display,config,EGL14.EGL_NO_CONTEXT,
            new int[]{EGL14.EGL_CONTEXT_CLIENT_VERSION,2,EGL14.EGL_NONE},0);
        parking=EGL14.eglCreatePbufferSurface(display,config,
            new int[]{EGL14.EGL_WIDTH,1,EGL14.EGL_HEIGHT,1,EGL14.EGL_NONE},0);
        if(!EGL14.eglMakeCurrent(display,parking,parking,glContext))throw new IllegalStateException("eglMakeCurrent");
        CubismFramework.Option opt=new CubismFramework.Option();
        opt.logFunction=message->Log.i("ShirokoCubism",message);
        opt.loggingLevel=CubismFrameworkConfig.LogLevel.WARNING;
        opt.loadFileFunction=name->Files.read(context,name);
        if(!CubismFramework.isInitialized()){
            CubismFramework.startUp(opt);CubismFramework.initialize();
        }
        Log.i("Shiroko","GL "+GLES20.glGetString(GLES20.GL_VERSION));
    }
    private void wake() {
        handler.removeCallbacks(tick);
        scheduled=true;handler.post(tick);
    }
    private final Runnable tick=new Runnable() {
        @Override public void run() {
            scheduled=false;
            long now=SystemClock.uptimeMillis(),next=Long.MAX_VALUE;
            for(Target target:targets) {
                if(target.removed||!target.visible||target.width<1||target.height<1||!target.error.isEmpty())continue;
                boolean ambient=target.requestedMode==SceneState.AMBIENT;
                if(!target.interactive&&!ambient)continue;
                if(now<target.due){next=Math.min(next,target.due);continue;}
                if(ambient&&!target.dirty&&!target.state.transitioning())continue;
                try {
                    if(!EGL14.eglMakeCurrent(display,target.surface,target.surface,glContext))
                        throw new IllegalStateException("EGL context unavailable");
                    if(target.local==null)target.local=target.override<0?options:new Options(context,target.override==1);
                    Options options=target.local;
                    if(target.scene!=null&&target.scene.prism!=options.prism){target.scene.close();target.scene=null;}
                    if(target.scene==null)target.scene=new SceneRenderer(context,target.width,target.height,options.prism);
                    float dt=target.previous==0?1f/30f:Math.min(.1f,(now-target.previous)/1000f);
                    target.previous=now;
                    target.scene.render(target.width,target.height,dt,target.state,options,
                        target.tiltX,target.tiltY);
                    if(!EGL14.eglSwapBuffers(display,target.surface))throw new IllegalStateException("eglSwapBuffers");
                    target.stats=target.scene.diagnostics();
                    target.dirty=false;
                    int fps=options.fps;
                    if(target.saver)fps=Math.min(fps,15);
                    if(!target.saver && target.state.transitioning())fps=60;
                    else if(target.requestedMode==SceneState.LOCK)fps=Math.min(fps,24);
                    if(ambient&&!target.state.transitioning())continue;
                    target.due=now+Math.max(16,1000/Math.max(1,fps));
                    next=Math.min(next,target.due);
                }catch(Throwable error){
                    if(target.removed||!target.nativeSurface.isValid())continue;
                    int eglError=EGL14.eglGetError();
                    if(eglError==EGL14.EGL_CONTEXT_LOST&&target.recoveries<2){
                        try{recoverContext();target.recoveries++;next=now+100;}
                        catch(Throwable recoveryError){fail(target,recoveryError);}
                    }else fail(target,error);
                }
            }
            if(next!=Long.MAX_VALUE) {
                scheduled=true;handler.postDelayed(this,Math.max(1,next-SystemClock.uptimeMillis()));
            }
        }
    };
    private void recoverContext() {
        Log.w("Shiroko","Rebuilding EGL context after GPU context loss");
        for(Target target:targets){
            if(target.scene!=null){try{target.scene.close();}catch(Throwable ignored){}target.scene=null;}
            if(target.surface!=EGL14.EGL_NO_SURFACE)EGL14.eglDestroySurface(display,target.surface);
            target.surface=EGL14.EGL_NO_SURFACE;
        }
        CubismRendererAndroid.staticRelease();
        EGL14.eglMakeCurrent(display,EGL14.EGL_NO_SURFACE,EGL14.EGL_NO_SURFACE,EGL14.EGL_NO_CONTEXT);
        EGL14.eglDestroySurface(display,parking);EGL14.eglDestroyContext(display,glContext);
        EGL14.eglTerminate(display);display=EGL14.EGL_NO_DISPLAY;initialize();
        for(Target target:targets){
            if(target.nativeSurface.isValid())
                target.surface=EGL14.eglCreateWindowSurface(display,config,target.nativeSurface,
                    new int[]{EGL14.EGL_NONE},0);
            target.previous=0;target.due=0;target.dirty=true;
        }
    }
    private void fail(Target target,Throwable error) {
        target.error=error.toString();Log.e("Shiroko","Render failure",error);
    }
    String diagnostics(Target target) {
        if(target==null)return "surface absent";
        return "visible="+target.visible+" interactive="+target.interactive+" mode="+target.requestedMode
            +" size="+target.width+"x"+target.height+" "+target.stats+" error="+target.error;
    }
}
