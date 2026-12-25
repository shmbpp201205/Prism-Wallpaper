package com.shiroko.bridge;

import android.app.*;
import android.content.*;
import android.content.res.Configuration;
import android.graphics.*;
import android.graphics.drawable.*;
import android.net.Uri;
import android.os.Bundle;
import android.view.*;
import android.widget.*;
import java.util.List;
import de.robv.android.xposed.*;
import static de.robv.android.xposed.XposedHelpers.*;

/** Native Settings header and in-process child pages. No launcher activity. */
final class SettingsEntry {
    static final String TITLE="Live2D动态超级壁纸", PKG="com.shiroko.wallpaper";
    static final Uri URI=Uri.parse("content://com.shiroko.wallpaper.preferences");
    static final long ID=0x5348524fL;
    static void install(ClassLoader loader){
        try{
            Class<?> host=findClass("com.android.settings.MiuiSettings",loader);
            Class<?> header=findClass("com.android.settingslib.miuisettings.preference.PreferenceActivity$Header",loader);
            findAndHookMethod(host,"onHeaderClick",header,int.class,new XC_MethodHook(){
                protected void beforeHookedMethod(MethodHookParam p){
                    if(getLongField(p.args[0],"id")!=ID)return;
                    p.setResult(null);
                    Activity a=(Activity)p.thisObject;
                    try{new SettingsEntry(a).show(false);}catch(Throwable e){failure(a,e);}
                }
            });
            findAndHookMethod(host,"updateHeaderList",List.class,new XC_MethodHook(){
                @SuppressWarnings("unchecked") protected void afterHookedMethod(MethodHookParam p){
                    if(p.hasThrowable())return;
                    List<Object> rows=(List<Object>)p.args[0];
                    for(Object row:rows)if(header.isInstance(row)&&getLongField(row,"id")==ID)return;
                    Activity a=(Activity)p.thisObject;
                    if(a.getPackageManager().resolveContentProvider(URI.getAuthority(),0)==null)return;
                    Object item=newInstance(header);
                    setLongField(item,"id",ID);setObjectField(item,"title",TITLE);
                    setObjectField(item,"intent",new Intent(PKG+".PREFERENCES").setPackage(PKG));
                    int anchor=a.getResources().getIdentifier("other_advanced_settings","id",a.getPackageName());
                    int index=rows.size();
                    for(int i=0;i<rows.size();i++){
                        Object row=rows.get(i);
                        if(!header.isInstance(row))continue;
                        CharSequence title=(CharSequence)getObjectField(row,"title");
                        int label=getIntField(row,"titleRes");
                        if(label!=0)try{title=a.getText(label);}catch(android.content.res.Resources.NotFoundException ignored){}
                        if((anchor!=0&&getLongField(row,"id")==anchor)||"更多设置".contentEquals(title==null?"":title)){
                            index=i;break;
                        }
                    }
                    setIntField(item,"groupId",index<rows.size()?getIntField(rows.get(index),"groupId"):5);
                    int icon=a.getResources().getIdentifier("com_android_thememanager","drawable",a.getPackageName());
                    setIntField(item,"iconRes",icon!=0?icon:android.R.drawable.ic_menu_gallery);
                    rows.add(index,item);XposedBridge.log("ShirokoSettings: header before more="+(index<rows.size()-1));
                }
            });
        }catch(Throwable e){XposedBridge.log("ShirokoSettings: "+e);}
    }
    static void failure(Activity a,Throwable e){
        XposedBridge.log("ShirokoSettings: "+e);
        Toast.makeText(a,"暂时无法读取白子壁纸设置",Toast.LENGTH_SHORT).show();
    }
    final Activity a;
    final int ink,muted,base,panel,fill,blue;
    Bundle values;
    LinearLayout body,group;
    Dialog dialog;
    final android.os.Binder owner=new android.os.Binder();
    int scene;boolean prism;
    Bundle args(){Bundle b=new Bundle();b.putBoolean("prism",prism);return b;}
    EditText caption(String name,String key){
        group.addView(label(name,13,muted));EditText input=new EditText(a);
        input.setText(values.getString(key));input.setTextColor(ink);input.setSingleLine(true);input.setHint("留空隐藏");input.setHintTextColor(muted);
        input.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(48)});
        input.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE);
        input.setOnEditorActionListener((v,id,event)->{v.clearFocus();return false;});
        Runnable write=()->{try{Bundle b=args();b.putString("text",input.getText().toString());values=a.getContentResolver().call(URI,"set",key,b);}catch(Throwable e){failure(a,e);}};
        input.addTextChangedListener(new android.text.TextWatcher(){public void beforeTextChanged(CharSequence s,int i,int n,int m){} public void onTextChanged(CharSequence s,int i,int n,int m){} public void afterTextChanged(android.text.Editable s){input.removeCallbacks(write);input.postDelayed(write,240);}});
        input.addOnAttachStateChangeListener(new View.OnAttachStateChangeListener(){public void onViewAttachedToWindow(View v){}public void onViewDetachedFromWindow(View v){v.removeCallbacks(write);write.run();}});
        group.addView(input,-1,dp(54));
        return input;
    }
    void lockCaptions(){
        section("锁屏文字");
        EditText title=caption("标题","title"),credit=caption("署名","credit");
        TextView reset=label("恢复默认文字",16,blue);
        reset.setGravity(Gravity.CENTER);
        reset.setOnClickListener(v->{
            // Reuse the edit listeners so pending writes are replaced, including on dismissal.
            title.setText("Distorted Fate");
            credit.setText("Sakuzyo");
            title.clearFocus();
            credit.clearFocus();
            a.getSystemService(android.view.inputmethod.InputMethodManager.class)
                .hideSoftInputFromWindow(v.getWindowToken(),0);
        });
        group.addView(reset,-1,dp(52));
    }
    boolean attached,showing;
    void render(String action,Bundle data){
        data.putBoolean("prism",prism);data.putBinder("owner",owner);data.putInt("mode",scene);
        try{a.getContentResolver().call(URI,"preview",action,data);}
        catch(Throwable e){XposedBridge.log("ShirokoSettings preview: "+e);}
    }
    void livePreview(ScrollView scroll){
        TextureView display=new TextureView(a);
        FrameLayout phone=new FrameLayout(a);
        phone.setBackground(round(Color.BLACK,20));phone.setClipToOutline(true);
        phone.addView(display,-1,-1);
        android.util.DisplayMetrics metrics=a.getResources().getDisplayMetrics();
        int h=Math.min(dp(420),(int)(metrics.heightPixels*.45f));
        LinearLayout.LayoutParams phoneSize=new LinearLayout.LayoutParams(
            Math.round(h*(float)Math.min(metrics.widthPixels,metrics.heightPixels)/Math.max(metrics.widthPixels,metrics.heightPixels)),h);
        phoneSize.gravity=Gravity.CENTER_HORIZONTAL;phoneSize.setMargins(0,dp(8),0,dp(4));
        body.addView(phone,phoneSize);
        Runnable visibility=()->{
            boolean active=display.hasWindowFocus()&&display.getGlobalVisibleRect(new Rect());
            if(!attached||active==showing)return;
            showing=active;Bundle b=new Bundle();b.putBoolean("visible",active);render("visible",b);
        };
        scroll.setOnScrollChangeListener((v,x,y,ox,oy)->visibility.run());
        display.getViewTreeObserver().addOnWindowFocusChangeListener(f->visibility.run());
        display.setSurfaceTextureListener(new TextureView.SurfaceTextureListener(){
            public void onSurfaceTextureAvailable(SurfaceTexture texture,int w,int h){
                Surface surface=new Surface(texture);
                Bundle b=new Bundle();b.putParcelable("surface",surface);b.putInt("width",w);b.putInt("height",h);
                try{render("attach",b);attached=true;showing=true;}finally{surface.release();}
                display.post(visibility);
            }
            public void onSurfaceTextureSizeChanged(SurfaceTexture t,int w,int h){onSurfaceTextureAvailable(t,w,h);}
            public boolean onSurfaceTextureDestroyed(SurfaceTexture t){
                if(attached)render("detach",new Bundle());attached=false;return true;
            }
            public void onSurfaceTextureUpdated(SurfaceTexture t){}
        });
        group=col();body.addView(group,-1,-2);
        choices("scene",new String[]{"桌面","锁屏","息屏"},0,1,2);
        TextView hint=label("预览仅显示壁纸，时间和通知由系统叠加",12,muted);
        hint.setGravity(Gravity.CENTER);body.addView(hint);
        TextView apply=label("预览并应用壁纸",16,Color.WHITE);
        apply.setGravity(Gravity.CENTER);apply.setBackground(round(blue,24));
        apply.setOnClickListener(v->{try{preview();}catch(Throwable e){failure(a,e);}});
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(48));lp.topMargin=dp(14);body.addView(apply,lp);
    }
    SettingsEntry(Activity a){
        this.a=a;
        boolean dark=(a.getResources().getConfiguration().uiMode&Configuration.UI_MODE_NIGHT_MASK)==Configuration.UI_MODE_NIGHT_YES;
        ink=dark?0xfff4f4f4:0xff141414;muted=dark?0xffa0a0a5:0xff75757b;
        base=dark?0xff000000:0xfff6f6f8;panel=dark?0xff1c1c1e:0xffffffff;
        fill=dark?0xff303033:0xffeeeeF2;blue=dark?0xff508aff:0xff246bfa;
    }
    int dp(float d){return Math.round(d*a.getResources().getDisplayMetrics().density);}
    GradientDrawable round(int color,float radius){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));return d;}
    TextView label(String s,int size,int color){TextView t=new TextView(a);t.setText(s);t.setTextColor(color);t.setTextSize(size);t.setGravity(Gravity.CENTER_VERTICAL);return t;}
    LinearLayout col(){LinearLayout v=new LinearLayout(a);v.setOrientation(LinearLayout.VERTICAL);return v;}
    LinearLayout row(){LinearLayout r=new LinearLayout(a);r.setGravity(Gravity.CENTER_VERTICAL);r.setMinimumHeight(dp(58));group.addView(r,-1,-2);return r;}
    void section(String title){
        TextView cap=label(title,13,muted);cap.setPadding(dp(13),dp(19),0,dp(8));body.addView(cap);
        group=col();group.setPadding(dp(18),dp(3),dp(18),dp(3));group.setBackground(round(panel,19));body.addView(group,-1,-2);
    }
    void link(String title,Runnable action){
        LinearLayout r=row();r.addView(label(title,17,ink),new LinearLayout.LayoutParams(0,-2,1));
        r.addView(label("›",28,muted));r.setOnClickListener(v->{try{action.run();}catch(Throwable e){failure(a,e);}});
    }
    void save(String key,int n){
        try{Bundle arg=args();arg.putInt("value",n);values=a.getContentResolver().call(URI,"set",key,arg);}
        catch(Throwable e){failure(a,e);dialog.dismiss();}
    }
    void toggle(String title,String key){
        LinearLayout r=row();r.addView(label(title,16,ink),new LinearLayout.LayoutParams(0,-2,1));
        Switch s=new Switch(a);s.setChecked(values.getInt(key)!=0);s.setContentDescription(title);
        s.setOnCheckedChangeListener((b,on)->save(key,on?1:0));r.addView(s);r.setOnClickListener(v->s.toggle());
    }
    void choices(String key,String[] labels,int... nums){
        LinearLayout bar=new LinearLayout(a);bar.setBackground(round(fill,14));bar.setPadding(dp(3),dp(3),dp(3),dp(3));
        LinearLayout.LayoutParams params=new LinearLayout.LayoutParams(-1,dp(46));params.setMargins(0,dp(10),0,dp(10));group.addView(bar,params);
        for(int i=0;i<labels.length;i++){
            TextView chip=label(labels[i],14,ink);chip.setGravity(Gravity.CENTER);final int n=nums[i];
            bar.addView(chip,new LinearLayout.LayoutParams(0,-1,1));
            chip.setOnClickListener(v->{
                if("scene".equals(key)){scene=n;if(attached)render("mode",new Bundle());}
                else save(key,n);
                paint(bar,nums,n);
            });
        }
        paint(bar,nums,values.getInt(key));
    }
    void paint(LinearLayout bar,int[] nums,int n){
        for(int i=0;i<nums.length;i++){
            TextView chip=(TextView)bar.getChildAt(i);boolean selected=nums[i]==n;
            chip.setSelected(selected);chip.setBackground(selected?round(panel,11):null);chip.setTextColor(selected?blue:ink);
        }
    }
    void slider(String title,String key,int low,int high){
        int initial=values.getInt(key);LinearLayout r=row();r.addView(label(title,16,ink),new LinearLayout.LayoutParams(0,-2,1));
        TextView value=label(initial+"%",15,muted);r.addView(value);
        SeekBar bar=new SeekBar(a);bar.setMax(high-low);bar.setProgress(initial-low);bar.setContentDescription(title);
        bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
            public void onProgressChanged(SeekBar b,int n,boolean user){value.setText((low+n)+"%");if(user&&!b.isPressed())save(key,low+n);}
            public void onStartTrackingTouch(SeekBar b){}
            public void onStopTrackingTouch(SeekBar b){save(key,low+b.getProgress());}
        });group.addView(bar,-1,dp(38));
    }
    void preview(){
        a.startActivity(new Intent().setClassName("com.android.thememanager","com.android.thememanager.superwallpaper.activity.UnitySuperWallpaperDetailActivity")
            .putExtra("id",prism?"prism":"shirokolive").putExtra("package_name",PKG).putExtra("desk_position_count",1)
            .putExtra("clock_position_x",.34f).putExtra("clock_position_y",.12f)
            .putExtra("dual_clock_position_x_anchor_right",.65f).putExtra("dual_clock_position_y",.60f));
    }
    void show(boolean detail){
        if(detail)values=a.getContentResolver().call(URI,"read",null,args());
        dialog=new Dialog(a,android.R.style.Theme_Material_NoActionBar);
        LinearLayout root=col();root.setBackgroundColor(base);
        root.setOnApplyWindowInsetsListener((v,in)->{
            android.graphics.Insets b=in.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            v.setPadding(b.left,b.top,b.right,b.bottom);return in;
        });
        TextView back=label("←",29,ink);back.setContentDescription("返回");back.setGravity(Gravity.CENTER);back.setOnClickListener(v->dialog.dismiss());root.addView(back,dp(64),dp(52));
        ScrollView scroll=new ScrollView(a);scroll.setVerticalScrollBarEnabled(false);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        body=col();body.setPadding(dp(16),0,dp(16),dp(40));scroll.addView(body);
        TextView title=label(detail?(prism?"棱光 · Prism":"白子"):TITLE,detail?31:26,ink);title.setPadding(dp(10),dp(4),0,dp(8));body.addView(title);
        if(!detail){
            section("我的壁纸");link("白子",()->new SettingsEntry(a).show(true));link("棱光 · Prism",()->{SettingsEntry e=new SettingsEntry(a);e.prism=true;e.show(true);});
        }else{
            livePreview(scroll);
            if(prism){
                section("锁屏到桌面过渡");
                choices("softUnlock",new String[]{"柔和","原版"},1,0);
                lockCaptions();
            }
            section("息屏显示");choices("aodSide",new String[]{"锁屏联动",prism?"月弧衬托时钟":"时钟与光环并排"},0,1);
            toggle("定时移动时钟","aodMove");toggle("显示通知图标","aodIcons");
            TextView note=label(prism?"月弧随时钟移动，通知由系统显示。下次息屏生效。":"并排时，光环跟随时钟移动。建议开启定时移动，减少屏幕残影。更改在下次息屏时生效。",13,muted);
            note.setPadding(dp(12),dp(8),dp(12),0);body.addView(note);
            section(prism?"桌面构图":"锁屏与桌面");slider("角色大小","scale",65,125);slider("垂直位置","vertical",-25,25);
            toggle("倾斜与滑动视差","parallax");if(!prism)toggle("解锁时放大角色","followSystem");
            section(prism?"桌面配色":"壁纸配色");choices("theme",new String[]{"随时间","日间","夜间"},0,1,2);
            section("动画帧率");choices("fps",new String[]{"24 fps","30 fps","60 fps"},24,30,60);
            section("壁纸管理");
            link("恢复默认构图",()->{save("scale",100);save("vertical",0);dialog.dismiss();SettingsEntry e=new SettingsEntry(a);e.prism=prism;e.show(true);});
        }
        dialog.setContentView(root);Window w=dialog.getWindow();w.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);w.setDecorFitsSystemWindows(false);
        w.setStatusBarColor(Color.TRANSPARENT);w.setNavigationBarColor(base);dialog.show();
        int mask=WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
        w.getInsetsController().setSystemBarsAppearance(base==0xff000000?0:mask,mask);
    }
}
