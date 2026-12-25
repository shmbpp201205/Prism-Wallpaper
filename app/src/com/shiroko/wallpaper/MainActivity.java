package com.shiroko.wallpaper;

import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.*;
import android.view.*;
import android.widget.*;

public final class MainActivity extends Activity implements SurfaceHolder.Callback {
    private RenderHub hub;
    private RenderHub.Target target;
    private SurfaceView surface;
    private TextView status, sceneLabel;
    private final Handler main=new Handler(Looper.getMainLooper());
    private int mode=SceneState.HOME;
    private boolean resumed;
    private int ink=0xffedf5fc, muted=0xff9bafc2, accent=0xff6de8df;
    private final Runnable health=new Runnable(){public void run(){
        if(target!=null)status.setText(target.error.isEmpty()?
            (checkSelfPermission("android.permission.AMBIENT_WALLPAPER")
                ==android.content.pm.PackageManager.PERMISSION_GRANTED
                ?"原生 Live2D · 系统息屏权限已获得":"原生 Live2D · 真实息屏尚未启用"):target.error);
        main.postDelayed(this,1000);
    }};
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);hub=RenderHub.get(this);
        getWindow().setStatusBarColor(0xff101b29);getWindow().setNavigationBarColor(0xff101b29);
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setBackgroundColor(0xff101b29);
        LinearLayout root=column();root.setPadding(dp(22),dp(18),dp(22),dp(32));scroll.addView(root);
        TextView eyebrow=text("S H I R O K O   /   L I V E 2 D",12,accent);root.addView(eyebrow);
        TextView title=text("白子 · 超级壁纸",28,ink);title.setTypeface(null,Typeface.BOLD);
        root.addView(title,spaced(-1,-2,5));
        status=text("正在准备模型…",12,muted);root.addView(status,spaced(-1,-2,6));

        FrameLayout preview=new FrameLayout(this);
        preview.setBackgroundColor(0xffdfe9ec);
        surface=new SurfaceView(this);surface.getHolder().addCallback(this);
        preview.addView(surface,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout overlays=column();overlays.setPadding(dp(16),dp(18),dp(16),dp(12));
        sceneLabel=text("桌面  /  HOME",12,0xff314b5a);overlays.addView(sceneLabel);
        TextView previewNotice=text("仅预览壁纸 · 时钟和图标由系统显示",10,0xff546a7c);
        overlays.addView(previewNotice);
        preview.addView(overlays,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));
        android.util.DisplayMetrics display=getResources().getDisplayMetrics();
        LinearLayout.LayoutParams phone=spaced(
            Math.round(dp(420)*display.widthPixels/(float)display.heightPixels),dp(420),20);
        phone.gravity=Gravity.CENTER_HORIZONTAL;
        root.addView(preview,phone);
        LinearLayout tabs=new LinearLayout(this);
        for(int i=0;i<3;i++) {
            final int selected=i;
            Button b=button(new String[]{"桌面","锁屏","息屏示意"}[i],false);
            b.setOnClickListener(v->selectMode(selected));
            tabs.addView(b,new LinearLayout.LayoutParams(0,dp(46),1));
        }
        root.addView(tabs,spaced(-1,-2,9));
        Button apply=button(MiuiIntegration.isXiaomi()?"小米超级壁纸 · 预览与应用":"应用到系统壁纸",true);apply.setOnClickListener(v->apply());
        root.addView(apply,spaced(-1,dp(54),18));
        TextView note=text(MiuiIntegration.isXiaomi()
            ?"先在 LSPosed 启用「白子壁纸 · 小米接口适配」，作用域选择 com.miui.miwallpaper，再重启手机。此按钮打开小米官方三阶段预览与应用页。"
            :"在系统预览中选择「桌面和锁屏」。锁屏及真实息屏显示以系统开放能力为准。",12,muted);
        root.addView(note,spaced(-1,-2,9));

        Options opts=new Options(this);
        LinearLayout ambient=card();root.addView(ambient,spaced(-1,-2,18));
        ambient.addView(text("息屏显示",18,ink));
        RadioGroup layouts=new RadioGroup(this);
        for(int i=0;i<2;i++){
            RadioButton choice=new RadioButton(this);
            choice.setId(View.generateViewId());choice.setTextColor(ink);choice.setTextSize(14);
            choice.setText(i==0?"锁屏联动 · 上方时钟，下方光环":"并排 · 左侧时钟，右侧光环");
            layouts.addView(choice,new RadioGroup.LayoutParams(-1,dp(48)));
            if(opts.side==(i==1))layouts.check(choice.getId());
        }
        layouts.setOnCheckedChangeListener((group,id)->{
            boolean side=id==group.getChildAt(1).getId();
            Options.prefs(this).edit().putBoolean("aodSide",side).apply();hub.settingsChanged();
        });
        ambient.addView(layouts,spaced(-1,-2,10));
        toggle(ambient,"定时移动时钟","aodMove",opts.drift);
        ambient.addView(text("并排时光环跟随时钟移动。建议开启，减少屏幕残影。",12,muted));
        toggle(ambient,"显示息屏通知图标","aodIcons",opts.icons);
        ambient.addView(text("下次息屏生效。通知图标遵循系统通知权限。",12,muted));
        LinearLayout settings=card();root.addView(settings,spaced(-1,-2,24));
        settings.addView(text("画面与性能",18,ink));
        settings.addView(text("帧率",12,muted),spaced(-1,-2,16));
        LinearLayout fps=new LinearLayout(this);
        for(int number:new int[]{24,30,60}) {
            Button b=button(number+" fps",false);
            b.setSelected(number==opts.fps);
            b.setOnClickListener(v->{
                Options.prefs(this).edit().putInt("fps",number).apply();hub.settingsChanged();
                Toast.makeText(this,"已设为 "+number+" fps；锁屏最高 24 fps，省电模式最高 15 fps",Toast.LENGTH_SHORT).show();
            });
            fps.addView(b,new LinearLayout.LayoutParams(0,dp(46),1));
        }
        settings.addView(fps);
        slider(settings,"角色大小","scale",65,125,Options.prefs(this).getInt("scale",100),"%");
        slider(settings,"垂直位置","vertical",-25,25,Options.prefs(this).getInt("vertical",0),"%");
        settings.addView(text("配色",12,muted),spaced(-1,-2,18));
        Spinner theme=new Spinner(this);
        ArrayAdapter<String> adapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,
            new String[]{"随时间 · 07:00—19:00 日间","日间 · 灰白几何","夜间 · 深蓝青色"});
        theme.setAdapter(adapter);theme.setSelection(opts.theme);
        theme.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){
            public void onItemSelected(android.widget.AdapterView<?> p,View v,int position,long id) {
                Options.prefs(MainActivity.this).edit().putInt("theme",position).apply();hub.settingsChanged();
            }
            public void onNothingSelected(android.widget.AdapterView<?> p){}
        });
        settings.addView(theme,spaced(-1,dp(48),4));
        toggle(settings,"倾斜与桌面滑动视差","parallax",opts.parallax);
        toggle(settings,"锁屏 → 桌面连续过渡","followSystem",opts.followSystem);
        Button reset=button("恢复默认构图",false);
        reset.setOnClickListener(v->{
            Options.prefs(this).edit().putInt("scale",100).putInt("vertical",0).putInt("fps",30)
                .putInt("theme",0).putBoolean("parallax",true).putBoolean("followSystem",true).apply();
            hub.settingsChanged();recreate();
        });
        settings.addView(reset,spaced(-1,dp(46),12));

        LinearLayout info=card();root.addView(info,spaced(-1,-2,18));
        info.addView(text("REDMI K90 · HyperOS 3",17,ink));
        info.addView(text("实时 Live2D / 原始循环动作 5.37 秒\n静态俯视光环 → 亮屏角色\n锁屏小景 → 解锁放大至桌面\n初版底部装饰；仅本地运行，无网络权限",12,muted),spaced(-1,-2,10));
        boolean ambientPermission=checkSelfPermission("android.permission.AMBIENT_WALLPAPER")
            ==android.content.pm.PackageManager.PERMISSION_GRANTED;
        info.addView(text("系统息屏壁纸权限："+(ambientPermission?"已获得":"未获得（普通安装版）"),12,
            ambientPermission?accent:muted),spaced(-1,-2,8));
        TextView details=text("官方目录需要「壁纸」作用域。真实息屏还需系统预装版和「系统界面、息屏」作用域。普通 APK 的「息屏示意」仅预览静态光环；系统版在原生权限已获得时补充小米 AOD 兼容识别。",12,muted);
        info.addView(details,spaced(-1,-2,12));
        if(MiuiIntegration.isXiaomi()){
            Button list=button("打开小米超级壁纸列表",false);
            list.setOnClickListener(v->{
                if(!MiuiIntegration.openSuperWallpaperList(this))
                    Toast.makeText(this,"小米超级壁纸列表入口不可用",Toast.LENGTH_LONG).show();
            });
            info.addView(list,spaced(-1,dp(46),12));
            Button aod=button("打开小米息屏样式",false);
            aod.setOnClickListener(v->{
                if(!MiuiIntegration.openAodPicker(this))
                    Toast.makeText(this,"本机未开放 APK 中记录的息屏样式入口",Toast.LENGTH_LONG).show();
            });
            info.addView(aod,spaced(-1,dp(46),12));
        }
        Button about=button("资源与运行库",false);
        about.setOnClickListener(v->new AlertDialog.Builder(this).setTitle("资源与运行库")
            .setMessage("砂狼白子模型与背景：bluearchive-cn.com 官网公开加载资源。\n"
                +"白子光环原始网格与贴图：KivoWiki 角色鉴赏页面。\n"
                +"Live2D Cubism SDK for Java 5 R6，© Live2D Inc.\n"
                +"该壁纸为个人本地制作版本，与小米、NEXON、Yostar、Live2D 无官方关联。\n"
                +"模型与背景的权利仍归原权利人。发布或商业使用前应取得相应许可。")
            .setPositiveButton("知道了",null).show());
        info.addView(about,spaced(-1,dp(46),12));
        setContentView(scroll);
        if(getIntent().hasExtra("preview_mode"))mode=getIntent().getIntExtra("preview_mode",0);
        selectMode(mode);
    }
    private void slider(LinearLayout parent,String name,String key,int min,int max,int initial,String suffix) {
        TextView label=text(name+"  "+initial+suffix,13,ink);parent.addView(label,spaced(-1,-2,18));
        SeekBar bar=new SeekBar(this);bar.setMax(max-min);bar.setProgress(initial-min);
        bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
            public void onProgressChanged(SeekBar b,int progress,boolean user) {
                label.setText(name+"  "+(progress+min)+suffix);
                if(user){Options.prefs(MainActivity.this).edit().putInt(key,progress+min).apply();hub.settingsChanged();}
            }
            public void onStartTrackingTouch(SeekBar b){}
            public void onStopTrackingTouch(SeekBar b){}
        });
        parent.addView(bar,spaced(-1,dp(42),2));
    }
    private void toggle(LinearLayout parent,String label,String key,boolean enabled) {
        Switch control=new Switch(this);control.setText(label);control.setTextSize(13);control.setTextColor(ink);control.setChecked(enabled);
        control.setOnCheckedChangeListener((b,value)->{Options.prefs(this).edit().putBoolean(key,value).apply();hub.settingsChanged();});
        parent.addView(control,spaced(-1,dp(52),8));
    }
    private void selectMode(int selected) {
        mode=selected;
        if(sceneLabel!=null)sceneLabel.setText(new String[]{"桌面  /  HOME","锁屏  /  LOCK","息屏示意  /  AMBIENT"}[mode]);
        if(target!=null)hub.refresh(target,mode,false);
    }
    private void apply() {
        if(MiuiIntegration.isXiaomi()){
            if(!MiuiIntegration.openWallpaperPicker(this))
                new AlertDialog.Builder(this).setTitle("小米壁纸入口不可用")
                    .setMessage("本机没有开放参考 APK 中记录的入口。请从系统的壁纸个性化页面打开超级壁纸；需要根据本机宿主诊断进一步适配。")
                    .setPositiveButton("知道了",null).show();
            return;
        }
        try {
            String version=getPackageManager().getPackageInfo(getPackageName(),0).versionName;
            if(version.endsWith("-system")&&checkSelfPermission("android.permission.AMBIENT_WALLPAPER")
                    !=android.content.pm.PackageManager.PERMISSION_GRANTED){
                new AlertDialog.Builder(this).setTitle("请通过 Root 模块安装")
                    .setMessage("这是系统预装版，需要作为系统应用加载后才能应用。请使用交付的 RootModule ZIP；普通安装请改用普通 APK。")
                    .setPositiveButton("知道了",null).show();return;
            }
        }catch(android.content.pm.PackageManager.NameNotFoundException ignored){}
        try {
            Intent intent=new Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER);
            intent.putExtra(WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT,
                new ComponentName(this,ShirokoWallpaperService.class));
            startActivity(intent);
        }catch(ActivityNotFoundException e) {
            try{startActivity(new Intent(WallpaperManager.ACTION_LIVE_WALLPAPER_CHOOSER));}
            catch(ActivityNotFoundException ignored){new AlertDialog.Builder(this).setMessage("请在系统设置 → 壁纸 → 动态壁纸中选择「白子 · 超级壁纸」。").setPositiveButton("知道了",null).show();}
        }
    }
    @Override public void surfaceCreated(SurfaceHolder holder) {}
    @Override public void surfaceChanged(SurfaceHolder holder,int format,int width,int height) {
        if(target==null)target=hub.attach(holder.getSurface(),width,height,-1);
        else{target.width=width;target.height=height;}
        target.visible=resumed;hub.refresh(target,mode,true);
    }
    @Override public void surfaceDestroyed(SurfaceHolder holder) {hub.detach(target);target=null;}
    @Override public void onResume() {
        super.onResume();resumed=true;
        if(target!=null){target.visible=true;hub.signal(target);}
        main.post(health);
    }
    @Override public void onPause() {
        resumed=false;main.removeCallbacksAndMessages(null);
        if(target!=null){target.visible=false;hub.signal(target);}
        super.onPause();
    }
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private TextView text(String content,int size,int color) {
        TextView view=new TextView(this);view.setText(content);view.setTextSize(size);view.setTextColor(color);
        view.setLineSpacing(dp(3),1f);return view;
    }
    private LinearLayout column(){LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);return layout;}
    private LinearLayout card(){
        LinearLayout layout=column();layout.setPadding(dp(16),dp(18),dp(16),dp(16));
        GradientDrawable bg=new GradientDrawable();bg.setColor(0xff192b3d);bg.setCornerRadius(dp(16));layout.setBackground(bg);return layout;
    }
    private Button button(String label,boolean primary) {
        Button button=new Button(this);button.setText(label);button.setAllCaps(false);button.setTextSize(13);
        button.setTextColor(primary?0xff102b35:ink);button.setMinHeight(0);button.setMinimumHeight(0);
        GradientDrawable bg=new GradientDrawable();bg.setColor(primary?accent:0xff233b50);bg.setCornerRadius(dp(10));
        button.setBackground(bg);button.setStateListAnimator(null);return button;
    }
    private LinearLayout.LayoutParams spaced(int width,int height,int top) {
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,height);lp.topMargin=dp(top);return lp;
    }
}
