package com.shiroko.bridge;

import android.app.BroadcastOptions;
import android.content.*;
import android.graphics.Point;
import android.view.*;
import android.widget.*;
import java.util.List;
import java.util.function.BooleanSupplier;
import de.robv.android.xposed.*;
import static de.robv.android.xposed.XposedHelpers.*;

/** Layout policy for Xiaomi's two native AOD clocks, restricted to the active wallpaper. */
final class AmbientLayout {
    private static final String PKG="com.shiroko.wallpaper";
    static volatile boolean prism,side,move=true,icons=true;
    private static Context host;
    private static void send(String suffix,float shift){
        Intent intent=new Intent(PKG+".AOD_"+suffix).setPackage(PKG)
            .addFlags(Intent.FLAG_RECEIVER_FOREGROUND).putExtra("shift",shift);
        host.sendBroadcast(intent,null,BroadcastOptions.makeBasic().setShareIdentityEnabled(true).toBundle());
    }
    static void connect(Context context){
        if(host!=null||context==null||android.os.Build.VERSION.SDK_INT<34)return;
        host=context;
        host.registerReceiver(new BroadcastReceiver(){
            public void onReceive(Context c,Intent i){
                if(!PKG.equals(getSentFromPackage()))return;
                move=i.getBooleanExtra("move",true);icons=i.getBooleanExtra("icons",true);
                prism=i.getBooleanExtra("prism",false);side=i.getBooleanExtra("side",false);
                XposedBridge.log("ShirokoAod: side="+side+" move="+move+" icons="+icons);
            }
        },new IntentFilter(PKG+".AOD_CONFIG"),Context.RECEIVER_EXPORTED);
        send("QUERY",0);
    }
    static void configure(Object style,boolean pair){
        int flags=getIntField(style,"mAttributeFlag");
        setIntField(style,"mAttributeFlag",icons?flags|2:flags&~2);
        if(!pair)return;
        float top=getFloatField(style,"sRangeTopRate");
        float span=Math.max(.01f,getFloatField(style,"sRangeBottomRate")-top);
        callMethod(style,"setData",prism?.365f:.412f,(.428f-top)/span,.62f,(.428f-top)/span,0);
        setFloatField(style,"mNotificationPositionY",((prism?.57f:.625f)-top)/span);
    }
    static void install(ClassLoader loader,Class<?> controller,BooleanSupplier active){
        Class<?> panel=findClass("com.miui.aod.AODView",loader);
        findAndHookMethod(controller,"updateTranslation",boolean.class,int.class,float.class,new XC_MethodHook(){
            protected void beforeHookedMethod(MethodHookParam p){
                if(!active.getAsBoolean())return;
                Object obj=p.thisObject;
                int mode=getIntField(obj,"mMode");
                Point screen=(Point)getObjectField(obj,"mScreenSize");
                if(screen==null||screen.y<=0)return;
                int step=getIntField(obj,"mAodMoveCurrent")/2;
                float shift=move?Math.max(-.144f,Math.min(.144f,(step-4)*.036f)):0;
                if(side&&mode==2){
                    p.args[1]=0;p.args[2]=shift*screen.y;
                    if(host!=null)send("POSITION",shift);
                }else if(!side&&mode==3){
                    // Bound travel above the separate halo, including the battery and icon row.
                    int top=getIntField(obj,"mViewTop"),height=getIntField(obj,"mViewHeight");
                    float upper=Math.max(.065f*screen.y,.565f*screen.y-height);
                    p.args[1]=0;p.args[2]=Math.min(upper,(.16f+shift*.62f)*screen.y)-top;
                }
            }
        });
        findAndHookMethod(panel,"handleUpdateIconsLinkage",new XC_MethodHook(){
            protected void beforeHookedMethod(MethodHookParam p){
                if(!active.getAsBoolean()||side)return;
                Object view=p.thisObject;
                if(!icons){p.setResult(null);return;}
                ViewGroup row=(ViewGroup)getObjectField(view,"mNotificationIcons");
                if(row==null)return;
                int count=((List<?>)getObjectField(view,"mNotificationArray")).size();
                setIntField(view,"mNotificationSize",count);
                String[] fields={"mFirstIcon","mSecondIcon","mThirdIcon","mForthIcon","mMoreNotiIcon"};
                for(int i=0;i<fields.length;i++){
                    ImageView icon=(ImageView)getObjectField(view,fields[i]);
                    if(icon==null)continue;
                    icon.animate().cancel();icon.setTranslationX(0);icon.setTranslationY(0);
                    icon.setScaleX(1);icon.setScaleY(1);icon.setAlpha(1);
                    if(i<4)callMethod(view,"bindView",icon,i);
                    else icon.setVisibility(count>4?View.VISIBLE:View.GONE);
                    if(icon.getVisibility()!=View.VISIBLE)icon.setVisibility(View.GONE);
                    icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
                }
                row.setClipChildren(false);row.setClipToPadding(false);
                if(row instanceof LinearLayout)((LinearLayout)row).setGravity(Gravity.CENTER);
                if(row.getParent() instanceof ViewGroup){
                    ViewGroup parent=(ViewGroup)row.getParent();
                    parent.setClipChildren(false);parent.setClipToPadding(false);
                }
                p.setResult(null);
            }
        });
    }
}
