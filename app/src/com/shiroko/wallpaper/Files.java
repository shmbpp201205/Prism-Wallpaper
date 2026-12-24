package com.shiroko.wallpaper;

import android.content.Context;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;

final class Files {
    static byte[] read(Context context, String name) {
        try (InputStream in = context.getAssets().open(name);
             ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[16384];
            int count;
            while ((count = in.read(buffer)) != -1) out.write(buffer, 0, count);
            return out.toByteArray();
        } catch (Exception error) {
            throw new IllegalStateException("Cannot load asset " + name, error);
        }
    }
}
