package com.shiroko.wallpaper;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.opengl.Matrix;
import java.nio.*;
import static android.opengl.GLES20.*;

/** Original Kivo halo geometry. Top view at rest, tilting only while waking. */
final class HaloMesh {
    private final int program,position,uv,matrix,color,sampler,texture,count;
    private final FloatBuffer vertices;
    private final ShortBuffer indices;
    private final float[] transform=new float[16];

    HaloMesh(Context context) {
        ByteBuffer data=ByteBuffer.wrap(Files.read(context,"halo/shiroko.halo"))
            .order(ByteOrder.LITTLE_ENDIAN);
        if(data.getInt()!=0x4f4c4148)throw new IllegalStateException("Invalid halo mesh");
        int vertexCount=data.getInt();count=data.getInt();
        if(vertexCount<1||vertexCount>65535||count<3||count%3!=0)
            throw new IllegalStateException("Invalid halo counts");
        vertices=ByteBuffer.allocateDirect(vertexCount*20).order(ByteOrder.nativeOrder()).asFloatBuffer();
        for(int i=0;i<vertexCount*5;i++)vertices.put(data.getFloat());
        vertices.position(0);
        indices=ByteBuffer.allocateDirect(count*2).order(ByteOrder.nativeOrder()).asShortBuffer();
        for(int i=0;i<count;i++)indices.put(data.getShort());
        indices.position(0);
        if(data.hasRemaining())throw new IllegalStateException("Trailing halo bytes");
        int vs=Quad.shader(GL_VERTEX_SHADER,"attribute vec3 p;attribute vec2 u;"
            +"uniform mat4 m;varying vec2 v;void main(){v=u;gl_Position=m*vec4(p,1.);}");
        int fs=Quad.shader(GL_FRAGMENT_SHADER,"precision mediump float;varying vec2 v;"
            +"uniform sampler2D t;uniform vec4 c;void main(){vec4 a=texture2D(t,v);"
            +"gl_FragColor=vec4(a.rgb*c.rgb*c.a,a.a*c.a);}");
        program=glCreateProgram();glAttachShader(program,vs);glAttachShader(program,fs);glLinkProgram(program);
        int[] status=new int[1];glGetProgramiv(program,GL_LINK_STATUS,status,0);
        if(status[0]==0)throw new IllegalStateException(glGetProgramInfoLog(program));
        glDeleteShader(vs);glDeleteShader(fs);
        position=glGetAttribLocation(program,"p");uv=glGetAttribLocation(program,"u");
        matrix=glGetUniformLocation(program,"m");color=glGetUniformLocation(program,"c");
        sampler=glGetUniformLocation(program,"t");
        byte[] bytes=Files.read(context,"halo/Shiroko_Original_Halo.png");
        Bitmap bitmap=BitmapFactory.decodeByteArray(bytes,0,bytes.length);
        texture=Quad.upload(bitmap);bitmap.recycle();
    }
    void draw(int width,int height,float x,float y,float diameter,float tilt,float rotation,
            float brightness,float opacity) {
        if(opacity<=.001f)return;
        Matrix.setIdentityM(transform,0);
        Matrix.translateM(transform,0,x*2/width-1,1-y*2/height,0);
        Matrix.scaleM(transform,0,diameter/width,diameter/height,-.1f);
        Matrix.rotateM(transform,0,rotation,0,0,1);
        Matrix.rotateM(transform,0,tilt,1,0,0);
        glDisable(GL_CULL_FACE);glDisable(GL_SCISSOR_TEST);
        glDepthMask(true);glClear(GL_DEPTH_BUFFER_BIT);
        glEnable(GL_DEPTH_TEST);glEnable(GL_BLEND);glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA);
        glUseProgram(program);glUniformMatrix4fv(matrix,1,false,transform,0);
        glUniform4f(color,brightness,brightness,brightness,opacity);
        glActiveTexture(GL_TEXTURE0);glBindTexture(GL_TEXTURE_2D,texture);glUniform1i(sampler,0);
        glBindBuffer(GL_ARRAY_BUFFER,0);glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,0);
        glEnableVertexAttribArray(position);glEnableVertexAttribArray(uv);
        vertices.position(0);glVertexAttribPointer(position,3,GL_FLOAT,false,20,vertices);
        vertices.position(3);glVertexAttribPointer(uv,2,GL_FLOAT,false,20,vertices);
        // Populate depth first so translucent back faces do not double the glow.
        glColorMask(false,false,false,false);glDepthMask(true);glDepthFunc(GL_LESS);
        glDrawElements(GL_TRIANGLES,count,GL_UNSIGNED_SHORT,indices);
        glColorMask(true,true,true,true);glDepthMask(false);glDepthFunc(GL_LEQUAL);
        glDrawElements(GL_TRIANGLES,count,GL_UNSIGNED_SHORT,indices);
        glDepthMask(true);glDisable(GL_DEPTH_TEST);
        glDisableVertexAttribArray(position);glDisableVertexAttribArray(uv);
    }
    void close(){glDeleteTextures(1,new int[]{texture},0);glDeleteProgram(program);}
}
