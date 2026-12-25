package com.shiroko.wallpaper;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Log;
import com.live2d.sdk.cubism.framework.math.CubismMatrix44;
import com.live2d.sdk.cubism.framework.model.CubismUserModel;
import com.live2d.sdk.cubism.framework.motion.CubismMotion;
import com.live2d.sdk.cubism.framework.rendering.android.CubismRendererAndroid;
import static android.opengl.GLES20.*;

final class ShirokoModel extends CubismUserModel {
    private CubismMotion idle;
    private int texture; private int[] atlases;
    private boolean diagnosed;
    float minX = Float.MAX_VALUE, maxX = -Float.MAX_VALUE;
    float minY = Float.MAX_VALUE, maxY = -Float.MAX_VALUE;
    final CubismMatrix44 projection = CubismMatrix44.create();
    private Anchor left,right;
    float ringX,ringY,ringWidth,ringAngle;

    // Bind two points inside the outer crossbars to the animated mesh once.
    // Coordinates are normalized against a 480-unit view of texture_00.
    private static final class Anchor {
        int mesh,i,j,k;
        float a,b;
        float at(float[] v,int axis){
            return a*v[i+axis]+b*v[j+axis]+(1-a-b)*v[k+axis];
        }
    }
    private Anchor bind(int mesh,float u,float v){
        float[] uv=model.getDrawableVertexUvs(mesh);
        short[] indices=model.getDrawableVertexIndices(mesh);
        u/=480f;v=1-v/480f;
        for(int n=0;n+2<indices.length;n+=3){
            int i=2*(indices[n]&65535),j=2*(indices[n+1]&65535),k=2*(indices[n+2]&65535);
            float x=uv[i]-uv[k],y=uv[i+1]-uv[k+1],s=uv[j]-uv[k],t=uv[j+1]-uv[k+1];
            float det=x*t-y*s;
            if(Math.abs(det)<1e-10f)continue;
            float a=((u-uv[k])*t-(v-uv[k+1])*s)/det,b=((v-uv[k+1])*x-(u-uv[k])*y)/det;
            if(a<0||b<0||a+b>1)continue;
            Anchor out=new Anchor();
            out.mesh=mesh;out.i=i;out.j=j;out.k=k;out.a=a;out.b=b;
            return out;
        }
        return null;
    }
    void trackRing(){
        if(left==null){ringX=.017f;ringY=-.43f;ringWidth=.267f;ringAngle=-12;return;}
        float[] v=model.getDrawableVertices(left.mesh);
        float lx=left.at(v,0),ly=left.at(v,1),rx=right.at(v,0),ry=right.at(v,1);
        float height=maxY-minY;
        ringX=((lx+rx)*.5f-minX-(maxX-minX)*.72f)/height;
        ringY=(minY+maxY-ly-ry)*.5f/height;
        ringWidth=(float)Math.hypot(rx-lx,ry-ly)*1.09f/height;
        ringAngle=(float)Math.toDegrees(Math.atan2(ry-ly,rx-lx));
    }

    ShirokoModel(Context context,int width,int height){this(context,width,height,false);}
    ShirokoModel(Context context, int width, int height,boolean prism) {
        loadModel(Files.read(context, prism?"prism/Prism.moc3":"model/shiroko/shiroko.moc3"), true);
        if (model == null) throw new IllegalStateException("Cubism rejected shiroko.moc3");
        idle = CubismMotion.create(Files.read(context, prism?"prism/Idle.motion3.json":"model/shiroko/motions/Scene1.motion3.json"));
        idle.setLoop(true); idle.setLoopFadeIn(false); idle.setFadeInTime(.3f);
        motionManager.startMotionPriority(idle, 1);
        model.update();
        for (int i = 0; i < model.getDrawableCount(); i++) {
            if(!prism){Anchor l=bind(i,153,285),r=bind(i,251,304);
            if(l!=null&&r!=null){left=l;right=r;}}
            float[] vertices = model.getDrawableVertices(i);
            for (int j = 0; j < vertices.length; j += 2) {
                minX = Math.min(minX, vertices[j]); maxX = Math.max(maxX, vertices[j]);
                minY = Math.min(minY, vertices[j+1]); maxY = Math.max(maxY, vertices[j+1]);
            }
        }
        trackRing();
        Log.i("Shiroko","Halo anchor="+(left==null?-1:left.mesh)+" pose="+ringX+","+ringY+","+ringWidth+","+ringAngle);
        setupRenderer(CubismRendererAndroid.create(width, height));
        if(prism){
            CubismRendererAndroid renderer=getRenderer();atlases=new int[4];
            for(int i=0;i<4;i++){
                byte[] bytes=Files.read(context,"prism/atlas2048_"+i+".webp");
                Bitmap bm=BitmapFactory.decodeByteArray(bytes,0,bytes.length);
                atlases[i]=Quad.upload(bm);bm.recycle();glGenerateMipmap(GL_TEXTURE_2D);renderer.bindTexture(i,atlases[i]);
            }
            texture=atlases[0];renderer.isPremultipliedAlpha(true);return;
        }
        byte[] data = Files.read(context, "model/shiroko/shiroko.2048/texture_00.png");
        Bitmap bitmap = BitmapFactory.decodeByteArray(data, 0, data.length);
        texture = Quad.upload(bitmap); bitmap.recycle();
        // The Cubism renderer samples this atlas with GL_LINEAR_MIPMAP_LINEAR.
        glGenerateMipmap(GL_TEXTURE_2D);
        CubismRendererAndroid renderer = getRenderer();
        renderer.bindTexture(0, texture);
        renderer.isPremultipliedAlpha(true);
    }
    void update(float seconds) {
        model.loadParameters();
        motionManager.updateMotion(model, seconds);
        model.saveParameters();
        model.update();
    }
    void draw(int width, int height, float x, float y, float targetHeight,
              float r, float g, float b, float alpha) {
        setRenderTargetSize(width,height);
        float scale = targetHeight / Math.max(.01f, maxY - minY);
        // The rifle extends far to the left: center the portrait, not the rifle.
        float cx = minX + (maxX-minX)*(atlases==null?.72f:.5f), cy = (minY + maxY) / 2;
        float[] a = projection.getArray();
        projection.loadIdentity();
        a[0] = scale * 2 / width; a[5] = scale * 2 / height;
        a[12] = x * 2 / width - 1 - a[0] * cx;
        a[13] = 1 - y * 2 / height - a[5] * cy;
        CubismRendererAndroid renderer = getRenderer();
        renderer.setMvpMatrix(projection);
        renderer.setModelColor(r,g,b,alpha);
        renderer.drawModel();
        if (!diagnosed) {
            int visible=0; float opacity=0;
            for(int i=0;i<model.getDrawableCount();i++){
                if(model.getDrawableDynamicFlagIsVisible(i))visible++;
                opacity+=model.getDrawableOpacity(i);
            }
            Log.i("Shiroko","Draw model visible="+visible+" count="+model.getDrawableCount()
                +" sumOpacity="+opacity+" texture="+glIsTexture(texture)+" mvp="+java.util.Arrays.toString(a)
                +" firstVertices="+java.util.Arrays.toString(java.util.Arrays.copyOf(model.getDrawableVertices(0),8)));
            diagnosed=true;
        }
    }
    void releaseModel() {
        delete();
        if(atlases!=null)glDeleteTextures(4,atlases,0);else glDeleteTextures(1, new int[]{texture}, 0);
    }
}
