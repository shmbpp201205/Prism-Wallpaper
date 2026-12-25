package com.shiroko.wallpaper;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.opengl.GLUtils;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import static android.opengl.GLES20.*;

final class Quad {
    private final int program, pos, uv, color, sampler;
    private final FloatBuffer positions = ByteBuffer.allocateDirect(32)
        .order(ByteOrder.nativeOrder()).asFloatBuffer();
    private final FloatBuffer texCoords = ByteBuffer.allocateDirect(32)
        .order(ByteOrder.nativeOrder()).asFloatBuffer();
    int texture, width, height;

    enum Blend { NORMAL, SCREEN, EXPOSURE, SKY }
    private final Blend blend;
    Quad(){this(Blend.NORMAL);}
    Quad(Blend blend) {
        this.blend=blend;
        String vertex = "attribute vec2 p;attribute vec2 u;varying vec2 v;"
            + "void main(){v=u;gl_Position=vec4(p,0.,1.);}";
        String fragment = "precision mediump float;varying vec2 v;uniform sampler2D t;"
            + "uniform vec4 c;void main(){vec4 a=texture2D(t,v);"
            + (blend==Blend.SKY
                ? "float f=c.a;if(c.r<0.0){float t=smoothstep(0.,1.,(c.a-.24*(1.-v.y))/.76);"
                    +"f=c.g>0.0?t:1.-t;"
                    +"a.rgb*=mix(vec3(1.),vec3(.72,.79,.88),c.b*f);}"
                    +"gl_FragColor=a*f;}"
                : "gl_FragColor=vec4(a.rgb*c.rgb*c.a,a.a*c.a);}");
        int vs = shader(GL_VERTEX_SHADER, vertex), fs = shader(GL_FRAGMENT_SHADER, fragment);
        program = glCreateProgram();
        glAttachShader(program, vs); glAttachShader(program, fs); glLinkProgram(program);
        int[] ok = new int[1]; glGetProgramiv(program, GL_LINK_STATUS, ok, 0);
        if (ok[0] == 0) throw new IllegalStateException(glGetProgramInfoLog(program));
        glDeleteShader(vs); glDeleteShader(fs);
        pos = glGetAttribLocation(program, "p"); uv = glGetAttribLocation(program, "u");
        color = glGetUniformLocation(program, "c"); sampler = glGetUniformLocation(program, "t");
        texCoords.put(new float[]{0,0,0,1,1,0,1,1}).position(0);
    }
    static int shader(int type, String source) {
        int id = glCreateShader(type); glShaderSource(id, source); glCompileShader(id);
        int[] ok = new int[1]; glGetShaderiv(id, GL_COMPILE_STATUS, ok, 0);
        if (ok[0] == 0) throw new IllegalStateException(glGetShaderInfoLog(id));
        return id;
    }
    void load(Context context, String name) {
        byte[] bytes = Files.read(context, name);
        Bitmap bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.length);
        if (bitmap == null) throw new IllegalStateException("Invalid image " + name);
        width = bitmap.getWidth(); height = bitmap.getHeight();
        texture = upload(bitmap); bitmap.recycle();
    }
    static int upload(Bitmap bitmap) {
        int[] ids = new int[1]; glGenTextures(1, ids, 0);
        glBindTexture(GL_TEXTURE_2D, ids[0]);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        GLUtils.texImage2D(GL_TEXTURE_2D, 0, bitmap, 0);
        return ids[0];
    }
    void draw(float left, float top, float right, float bottom,
              float r, float g, float b, float a) {
        glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_SCISSOR_TEST);
        glEnable(GL_BLEND);
        if(blend==Blend.SCREEN)glBlendFuncSeparate(GL_ONE,GL_ONE_MINUS_SRC_COLOR,GL_ZERO,GL_ONE);
        else if(blend==Blend.EXPOSURE)glBlendFuncSeparate(GL_DST_COLOR,GL_ONE,GL_ZERO,GL_ONE);
        else glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA);
        glUseProgram(program);
        positions.clear();
        positions.put(new float[]{left,top,left,bottom,right,top,right,bottom}).position(0);
        glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, texture);
        glUniform1i(sampler, 0); glUniform4f(color, r,g,b,a);
        glEnableVertexAttribArray(pos); glEnableVertexAttribArray(uv);
        glVertexAttribPointer(pos, 2, GL_FLOAT, false, 0, positions);
        glVertexAttribPointer(uv, 2, GL_FLOAT, false, 0, texCoords);
        glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
        glDisableVertexAttribArray(pos); glDisableVertexAttribArray(uv);
    }
    // The opaque sky covers both sides of the cut. Its lower edge changes first.
    void dissolveSky(float dx,float dy,float progress,boolean entering,boolean daylight){
        float x=dx*.6f,y=-dy*.6f;
        draw(x-1.06f,y+1.06f,x+1.06f,y-1.06f,-1,entering?1:-1,daylight?1:0,progress);
    }
    void close() { glDeleteTextures(1, new int[]{texture}, 0); glDeleteProgram(program); }
}
