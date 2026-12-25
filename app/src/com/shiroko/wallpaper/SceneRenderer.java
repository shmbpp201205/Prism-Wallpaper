package com.shiroko.wallpaper;

import android.content.Context;
import android.util.Log;
import static android.opengl.GLES20.*;

/** Real native Cubism rendering, with a continuous camera across wallpaper states. */
final class SceneRenderer {
    final boolean prism; PrismRenderer lunar; private final ShirokoModel model;
    private final HaloMesh halo;
    private final Quad background, foreground, twig;
    private long frames;
    private float seconds;

    SceneRenderer(Context context, int width, int height,boolean prism) {
        this.prism=prism;
        if(prism){lunar=new PrismRenderer(context,width,height);model=null;halo=null;background=foreground=twig=null;return;}
        background = new Quad(); background.load(context, "background/bgM1.bb677408.png");
        foreground = new Quad(); foreground.load(context, "background/bgM.e60904df.png");
        twig = new Quad(); twig.load(context, "background/twigM.embedded.png");
        model = new ShirokoModel(context, width, height);
        halo = new HaloMesh(context);
        Log.i("Shiroko", "Native Cubism ready; bounds=" + model.minX + "," + model.minY
            + "," + model.maxX + "," + model.maxY);
    }
    void render(int w, int h, float dt, SceneState state, Options options,
                float tiltX, float tiltY) {
        if(prism){lunar.render(w,h,dt,state,options,tiltX,tiltY);frames++;seconds+=dt;return;}
        state.step(dt, tiltX, tiltY, options.night());
        float a = state.ambient, n = state.night;
        float awake=1-a;
        float reveal=SceneState.smooth(SceneState.clamp((awake-.095f)/.79f,0,1));
        float r = mix(1f,.075f,n), g = mix(1f,.12f,n), b = mix(1f,.19f,n);
        glBindFramebuffer(GL_FRAMEBUFFER, 0); glViewport(0,0,w,h);
        glColorMask(true,true,true,true); glDisable(GL_SCISSOR_TEST);
        glClearColor(0,0,0,1);
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        float px = options.parallax ? state.tiltX * .028f + (state.page-.5f)*.025f : 0;
        float py = options.parallax ? state.tiltY * .018f : 0;
        float bgScale = Math.max(w / (float)background.width, h / (float)background.height) * 1.08f;
        float bw = background.width * bgScale, bh = background.height * bgScale;
        float bx = (w-bw)/2 + w*px*.35f, by = (h-bh)/2 + h*py*.35f;
        if(reveal>0)drawPixels(background,w,h,bx,by,bw,bh,r,g,b,1);

        // The original model motion is continuous while the camera changes.
        model.update(a > .985f ? 0 : Math.min(.1f,dt));
        // Lock uses the original smaller portrait; unlock moves closer on home.
        float zoom = mix(1.00f,.78f,state.lock) * (1f + state.zoom*.025f);
        zoom *= options.scale * (1f + (float)Math.sin(state.tap*Math.PI)*.025f);
        float x = w*(mix(.525f,.5f,state.lock) + px*(1-a));
        float y = h*(mix(.64f,.59f,state.lock) + options.vertical + py*(1-a));
        // A single rising camera: the portrait follows the ring even during the dissolve.
        float tilt=SceneState.smooth(Math.min(1,awake/.34f));
        float hx=0,hy=0,diameter=0;
        if(a>0){
            model.trackRing();
            float size=h*zoom;
            float move=awake*(1+.58f*(1-awake));
            hx=mix(w*(options.side?.688f:.5f+state.ambientX),x+size*model.ringX,move);
            hy=mix(h*((options.side?.495f:.675f)+(options.drift?state.ambientY:0)),y+size*model.ringY,move);
            diameter=mix(w*(options.side?.435f:.27f),size*model.ringWidth,move);
            zoom=diameter/(model.ringWidth*h);
            x=hx-h*zoom*model.ringX;
            y=hy-h*zoom*model.ringY;
        }
        if(reveal>0)model.draw(w,h,x,y,h*zoom,
            mix(1f,.69f,n),mix(1f,.80f,n),mix(1f,.94f,n),1);

        if(reveal>0){
            float fw = w*1.12f, fh = fw*foreground.height/foreground.width;
            drawPixels(foreground,w,h,-w*.06f,h-fh*.53f,fw,fh,r,g,b,1);
            float tw = w*.34f, th = tw*twig.height/twig.width;
            drawPixels(twig,w,h,-w*.04f+w*px*.5f,h*.79f-th,tw,th,r,g,b,.78f);
            // Opaque atlas as a black veil: fade the composite, never individual Cubism parts.
            if(reveal<1)background.draw(-1,1,1,-1,0,0,0,1-reveal);
        }
        if(reveal<1){
            halo.draw(w,h,hx,hy,diameter,tilt*73,tilt*model.ringAngle,mix(.40f,.93f,tilt),1-reveal);
        }
        frames++; seconds += dt;
        int error = glGetError();
        if (error != GL_NO_ERROR) throw new IllegalStateException("OpenGL error 0x" + Integer.toHexString(error));
    }
    private static void drawPixels(Quad q,int w,int h,float x,float y,float dw,float dh,
                                   float r,float g,float b,float alpha) {
        q.draw(x*2/w-1,1-y*2/h,(x+dw)*2/w-1,1-(y+dh)*2/h,r,g,b,alpha);
    }
    static float mix(float a,float b,float t) { return a+(b-a)*t; }
    String diagnostics() { return "frames="+frames+" animationSeconds="+seconds; }
    void close() {
        if(prism){lunar.close();return;}model.releaseModel(); halo.close(); background.close(); foreground.close(); twig.close();
    }
}
