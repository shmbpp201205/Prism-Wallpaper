package com.shiroko.wallpaper;
import android.content.Context;
import android.graphics.*;
import static android.opengl.GLES20.*;
import static com.shiroko.wallpaper.SceneState.*;
import static com.shiroko.wallpaper.SceneRenderer.mix;

final class PrismRenderer {
    final Context context;
    float time;
    final Quad[] props=new Quad[6];
    final ShirokoModel actor;
    final Quad sky,moon,rim,bloom,flare,fan,lines,day,night,white=new Quad(),text=new Quad();
    final Quad sun,pulse,ghosts,dawn=new Quad(Quad.Blend.EXPOSURE);
    boolean first=true;
    String lastTitle,lastCredit;
    int W,H;
    PrismRenderer(Context c,int w,int h){
        context=c;sky=load("sky.webp");moon=load("moon.webp");rim=load("crescent.webp");
        bloom=optics("Bloom");flare=optics("Flare");fan=optics("Fan");lines=optics("Lines");
        sun=optics("Sun");pulse=optics("Pulse");ghosts=optics("Ghosts");
        dawn.load(c,"prism/lunarDawn.png");
        day=new Quad(Quad.Blend.SKY);day.load(c,"prism/MorningSky.webp");
        night=new Quad(Quad.Blend.SKY);night.load(c,"prism/StarSky.webp");
        Bitmap px=Bitmap.createBitmap(1,1,Bitmap.Config.ARGB_8888);px.eraseColor(Color.WHITE);white.texture=Quad.upload(px);px.recycle();
        String[] names={"MauveWing","RoseWing","DuskGem","SunGem","Firefly","Ice"};
        for(int i=0;i<6;i++)props[i]=load(names[i]+".png");
        actor=new ShirokoModel(c,w,h,true);
    }
    Quad load(String path){Quad q=new Quad();q.load(context,"prism/"+path);return q;}
    Quad optics(String pass){Quad q=new Quad(Quad.Blend.SCREEN);q.load(context,"prism/lunar"+pass+".png");return q;}
    void lettering(Options o){
        if(o.title.equals(lastTitle)&&o.credit.equals(lastCredit))return;
        Bitmap b=Bitmap.createBitmap(1440,448,Bitmap.Config.ARGB_8888);Canvas canvas=new Canvas(b);
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);p.setColor(Color.WHITE);
        p.setTypeface(new Typeface.Builder(context.getAssets(),"prism/Saira.ttf").setFontVariationSettings("'wght' 300").build());
        for(int i=0;i<2;i++){
            String s=i==0?o.title:o.credit;if(s.isEmpty())continue;
            float y=i==0?126:332;
            p.setShadowLayer(14,0,2,0xcc16132b);
            if(s.equals(i==0?"Distorted Fate":"Sakuzyo")){
                byte[] bytes=Files.read(context,i==0?"prism/title.png":"prism/credit.png");Bitmap glyph=BitmapFactory.decodeByteArray(bytes,0,bytes.length);
                float width=i==0?1050:365,ht=width*glyph.getHeight()/glyph.getWidth();
                RectF rect=new RectF(720-width/2,y-ht/2,720+width/2,y+ht/2);
                Paint shadow=new Paint(p);shadow.setColorFilter(new PorterDuffColorFilter(0x99141422,PorterDuff.Mode.SRC_IN));shadow.setMaskFilter(new BlurMaskFilter(10,BlurMaskFilter.Blur.NORMAL));canvas.drawBitmap(glyph,null,rect,shadow);
                canvas.drawBitmap(glyph,null,rect,p);glyph.recycle();
            }else{
                p.setTextAlign(Paint.Align.CENTER);p.setTextSize(i==0?82:51);p.setLetterSpacing(.49f);
                if(p.measureText(s)>1240)p.setLetterSpacing(.12f);
                if(p.measureText(s)>1240)p.setTextSize(p.getTextSize()*1240/p.measureText(s));
                canvas.drawText(s,720,y-(p.ascent()+p.descent())/2,p);
            }
        }
        if(text.texture!=0)glDeleteTextures(1,new int[]{text.texture},0);
        text.texture=Quad.upload(b);b.recycle();lastTitle=o.title;lastCredit=o.credit;
    }
    void plate(Quad q,float x,float y,float width,float height,float opacity){
        if(opacity>0)q.draw(2*x-1-width/W,1-2*y+height/H,2*x-1+width/W,1-2*y-height/H,1,1,1,opacity);
    }
    float ramp(float t){return smooth(clamp(t,0,1));}
    void rise(float cx,float cy,float diameter,float t,float unlock,boolean waking){
        // Seconds relative to first contact (frame 541 of the reference).
        float edge=cy+.5f*diameter/H;
        float contact=ramp(t/.066f);
        float spread=ramp(t/.38f);
        float burst=waking?ramp((t-.327f)/.057f)*(1-ramp((t-.384f)/.177f))*(1-ramp(unlock/.14f)):0;
        float settle=ramp((t-.385f)/.39f);
        float terrain=.27f*ramp((t+.11f)/.44f)+.73f*ramp((t-.24f)/.54f);
        float beams=ramp((t-.01f)/.67f);
        plate(sky,.5f,.5f,W,H,ramp((t+.2f)/.6f));
        float fanSize=diameter*(.9f+.1f*beams);
        float lineSize=diameter*(.92f+.08f*beams);
        plate(fan,cx,cy+fanSize*.5f/H,fanSize,fanSize*.5f,beams*.83f);
        plate(lines,cx,cy+lineSize*.5f/H,lineSize,lineSize*.5f,ramp(t/.56f));
        plate(rim,cx,cy,diameter,diameter,1);
        plate(moon,cx,cy,diameter,diameter,terrain);
        float disc=diameter*(.04f+.31f*spread);
        plate(sun,cx,edge+disc*.051f/H,disc,disc,contact*(1-settle));
        plate(ghosts,cx,edge-diameter*.35f/H,diameter*.64f,diameter*.5f,
                spread*(.77f-.5f*settle));
        plate(bloom,cx,edge,diameter,diameter*.5f,ramp((t-.22f)/.5f));
        plate(flare,cx,edge,diameter,diameter*.5f,ramp((t-.3f)/.46f));
        plate(pulse,cx,edge+.018f*diameter/H,diameter,diameter*.25f,burst);
        if(burst>0)white.draw(-1,1,1,-1,1,.88f,.79f,.135f*burst);
        float letters=ramp((t-.33f)/.075f)*(1-ramp(unlock/.30f));
        float height=W*448/1440f;
        if(burst>0)for(int j=-6;j<=6;j++){
            float y=.577f+j*.005f*burst;
            text.draw(-1,1-2*y+height/H,1,1-2*y-height/H,.43f,.69f,1,.26f*burst*letters);
        }
        plate(text,.5f,.577f,W,height,letters);
    }
    void render(int w,int h,float dt,SceneState s,Options o,float tx,float ty){
        W=w;H=h;
        boolean dark=o.night();
        if(first){s.night=dark?1:0;first=false;}
        s.step(dt,tx,ty,dark,o.softUnlock);lettering(o);
        glBindFramebuffer(GL_FRAMEBUFFER,0);glViewport(0,0,w,h);glColorMask(true,true,true,true);glDisable(GL_SCISSOR_TEST);glClearColor(0,0,0,1);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
        float a=s.ambient,awake=1-a,n=s.night;
        boolean soft=o.softUnlock;
        float unlock=soft?s.softHome:1-(float)Math.pow(Math.max(s.lock,a),.25);
        float flash=!soft&&dark?ramp((unlock-.13f)/.24f)*(1-ramp((unlock-.37f)/.52f)):0;
        float dx=o.parallax?(s.tiltX*.042f+(s.page-.5f)*.05f):0,dy=o.parallax?s.tiltY*.021f:0;
        float daylight=ramp((unlock-.02f)/.35f)*(1-ramp((unlock-.37f)/.47f));
        float skyMix=unlock<.37f?ramp((unlock-.16f)/.21f):1-ramp((unlock-.37f)/.24f);
        final float crossover=soft?.46f:.37f;
        if(unlock<crossover){
            // Invert SceneState's smoothstep so the timings stay linear through a reversal.
            float sec=1.12f*(.5f-(float)Math.sin(Math.asin(1-2*awake)/3));
            float travel=1-ramp(sec/.55f);
            float cx=mix(.5f,o.side?.495f:.5f,travel);
            float cy=mix(.30f,(o.side?.366f:.576f)+(o.side&&o.drift?s.ambientY:0),travel);
            float size=mix(1.80f*w,(o.side?.686f:.86f)*w,travel);
            if(soft){
                float lift=ramp(unlock/crossover);
                cy-=.042f*lift;
                size*=1-.036f*lift;
            }
            rise(cx,cy,size,sec-.335f,unlock,s.mode==LOCK);
        }else{
            plate(day,.5f+dx*.3f,.5f+dy*.3f,w*1.06f,h*1.06f,1);plate(night,.5f+dx*.3f,.5f+dy*.3f,w*1.06f,h*1.06f,n);
            time+=dt;float wave=(float)Math.sin(time*.74f);
            plate(props[2],.87f-dx,.202f+wave*.009f,w*.19f,w*.19f,.74f);
            plate(props[3],.073f-dx,.33f-wave*.012f,w*.29f,w*.29f,.85f);
            plate(props[4],.13f-dx,.29f-wave*.012f,w*.11f,w*.11f,.9f);
            actor.update(dt);
            float zoom=soft?.036f*(1-ramp((unlock-crossover)/(1-crossover))):(dark?.13f:.058f)*(1-unlock);
            float scale=Math.min(h*.67f,w*1.46f)*o.scale*(1+zoom);
            actor.draw(w,h,w*(.535f+dx)-scale*.347f,h*(.70f+o.vertical+dy),scale,1-.21f*n,1-.15f*n,1-.04f*n,1);
            for(int i=0;i<4;i++){
                float phase=time*(1.4f+i*.13f)+i*5,xx=(i==0?.22f:i==1?.79f:i==2?.12f:.62f)+.036f*(float)Math.sin(phase*.43f);
                float yy=(i==0?.21f:i==1?.365f:i==2?.64f:.13f)+.017f*(float)Math.cos(phase*.5f);
                float sz=w*(i==0?.138f:i==3?.055f:.095f);
                plate(props[i%2],xx+dx,yy+dy,sz*(.79f+.21f*(float)Math.cos(phase*3)),sz*.73f,.95f);
            }
            plate(props[5],.9f+dx,.933f+wave*.013f,w*.34f,w*.68f,.84f);
            plate(props[4],.84f+dx,.837f+wave*.013f,w*.35f,w*.35f,.85f+.13f*wave);
        }
        if(soft){
            // Fade the finished scene as a whole, keeping overlapping Cubism parts opaque.
            if(unlock>0 && unlock<1){
                boolean entering=unlock<crossover;
                float phase=entering?unlock/crossover:(unlock-crossover)/(1-crossover);
                (dark?night:day).dissolveSky(dx,dy,phase,entering,!dark);
            }
        }else if(!dark&&daylight>0){
            // Pass through the actual morning sky. Increase exposure of light pigments
            // rather than placing a uniform purple/white veil over the character.
            plate(day,.5f+dx*.3f,.5f+dy*.3f,w*1.06f,h*1.06f,skyMix);
            float sweep=ramp(unlock/.76f);
            plate(dawn,.5f,.723f-.48f*sweep,w*(.76f+1.28f*sweep),h*(.38f+.99f*sweep),.39f*daylight);
            plate(pulse,.5f,.74f-.18f*sweep,w*1.4f,w*.35f,.43f*daylight);
        }
        if(flash>0){white.draw(-1,1,1,-1,.67f,.63f,1,flash);white.draw(-1,1,1,-1,1,1,1,flash*flash*flash);}
        int err=glGetError();if(err!=0)throw new IllegalStateException("Prism GL "+err);
    }
    void close(){actor.releaseModel();for(Quad q:props)q.close();for(Quad q:new Quad[]{sky,moon,rim,day,night,bloom,flare,fan,lines,sun,pulse,ghosts,dawn,white,text})q.close();}
}
