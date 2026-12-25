package com.shiroko.wallpaper;

import android.content.*;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.os.IBinder;
import android.view.Surface;

/** Only the Settings host can edit the wallpaper's public controls. */
public final class WallpaperPreferences extends ContentProvider {
    private IBinder owner;
    private IBinder.DeathRecipient death;
    private RenderHub.Target preview;
    private synchronized void close(IBinder token){
        if(owner==null||owner!=token)return;
        owner.unlinkToDeath(death,0);
        RenderHub.get(getContext()).releasePreview(preview);
        owner=null;preview=null;
    }
    private synchronized Bundle preview(String action,Bundle args){
        IBinder token=args.getBinder("owner");
        if(token==null)return Bundle.EMPTY;
        RenderHub hub=RenderHub.get(getContext());
        int mode=Math.max(0,Math.min(2,args.getInt("mode")));
        if("attach".equals(action)){
            Surface s=args.getParcelable("surface");
            if(s==null||!s.isValid())return Bundle.EMPTY;
            close(owner);
            death=()->close(token);
            try{token.linkToDeath(death,0);}
            catch(android.os.RemoteException dead){s.release();return Bundle.EMPTY;}
            owner=token;
            preview=hub.attach(s,args.getInt("width"),args.getInt("height"),args.getBoolean("prism")?1:0);
            preview.visible=true;hub.settingsChanged();hub.refresh(preview,mode,true);
        }else if(owner==token&&preview!=null){
            if("detach".equals(action))close(token);
            if("mode".equals(action))hub.refresh(preview,mode,false);
            if("visible".equals(action)){
                preview.visible=args.getBoolean("visible");hub.signal(preview);
            }
        }
        android.util.Log.i("Shiroko","Settings preview "+action+" "+hub.diagnostics(preview));
        return Bundle.EMPTY;
    }
    public boolean onCreate(){return true;}
    public Bundle call(String method,String key,Bundle args){
        Context c=getContext();
        c.enforceCallingPermission("android.permission.WRITE_SECURE_SETTINGS","Settings only");
        if(!"com.android.settings".equals(getCallingPackage()))throw new SecurityException("Settings only");
        if("preview".equals(method)&&args!=null)return preview(key,args);
        boolean prism=args!=null&&args.getBoolean("prism");
        SharedPreferences p=prism?c.createDeviceProtectedStorageContext().getSharedPreferences("prism",0):Options.prefs(c);
        if("activate".equals(method))Options.prefs(c).edit().putBoolean("activePrism",prism).apply();
        if("set".equals(method)&&args!=null&&key!=null){
            int v=args.getInt("value");
            SharedPreferences.Editor editor=p.edit();
            switch(key){
                case "softUnlock":
                    if(!prism)throw new IllegalArgumentException(key);
                    editor.putBoolean(key,v!=0);break;
                case "title":case "credit":String text=args.getString("text","").trim();if(text.length()<=48)editor.putString(key,text);break;
                case "aodMove":case "aodSide":case "aodIcons":case "parallax":case "followSystem":
                    editor.putBoolean(key,v!=0);break;
                case "scale":editor.putInt(key,Math.max(65,Math.min(125,v)));break;
                case "vertical":editor.putInt(key,Math.max(-25,Math.min(25,v)));break;
                case "fps":editor.putInt(key,v==24||v==60?v:30);break;
                case "theme":editor.putInt(key,Math.max(0,Math.min(2,v)));break;
                default:throw new IllegalArgumentException(key);
            }
            editor.apply();
            synchronized(this){if(preview!=null)RenderHub.get(c).settingsChanged();}
        }
        Bundle b=new Bundle();
        if(prism)b.putInt("softUnlock",p.getBoolean("softUnlock",true)?1:0);
        b.putString("title",p.getString("title","Distorted Fate"));b.putString("credit",p.getString("credit","Sakuzyo"));
        for(String k:new String[]{"aodSide","aodMove","aodIcons","parallax","followSystem"})
            b.putInt(k,p.getBoolean(k,prism||!k.equals("aodSide"))?1:0);
        b.putInt("scale",p.getInt("scale",100));b.putInt("vertical",p.getInt("vertical",0));
        b.putInt("theme",p.getInt("theme",0));b.putInt("fps",p.getInt("fps",30));return b;
    }
    public Cursor query(Uri u,String[] p,String s,String[] a,String o){return null;}
    public Uri insert(Uri u,ContentValues v){return null;}
    public int update(Uri u,ContentValues v,String s,String[] a){return 0;}
    public int delete(Uri u,String s,String[] a){return 0;}
    public String getType(Uri u){return null;}
}
