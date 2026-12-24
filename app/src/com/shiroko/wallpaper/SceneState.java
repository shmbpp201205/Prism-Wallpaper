package com.shiroko.wallpaper;

/** Frame-rate independent camera transitions; no system or rendering dependencies. */
final class SceneState {
    static final int HOME = 0, LOCK = 1, AMBIENT = 2;
    int mode = LOCK;
    float lock = 1f, ambient = 0f, tiltX, tiltY;
    float page = .5f, zoom, tap, night;
    float ambientX, ambientY;
    private float fromLock = 1f, fromAmbient, elapsed = 1f, ambientTime=1f;

    void setMode(int next, boolean immediate) {
        if (mode == next && !immediate) return;
        if (immediate || (next == AMBIENT) != (mode == AMBIENT)) {
            fromAmbient = ambient;
            ambientTime = immediate ? 1f : 0f;
        }
        mode = next;
        fromLock = lock;
        elapsed = immediate ? 1f : 0f;
        if (immediate) {
            lock = next == HOME ? 0f : 1f;
            ambient = next == AMBIENT ? 1f : 0f;
        }
    }
    void step(float seconds, float x, float y, boolean dark) {
        float dt = Math.max(0f, Math.min(.1f, seconds));
        elapsed = Math.min(1f, elapsed + dt / .95f);
        ambientTime = Math.min(1f, ambientTime + dt / 1.12f);
        float q = 1f - (float)Math.pow(1f - elapsed, 4);
        lock = fromLock + ((mode == HOME ? 0f : 1f) - fromLock) * q;
        ambient = fromAmbient + ((mode == AMBIENT ? 1f : 0f) - fromAmbient) * smooth(ambientTime);
        float smooth = 1f - (float)Math.exp(-dt * 5f);
        tiltX += (clamp(x, -.7f, .7f) - tiltX) * smooth;
        tiltY += (clamp(y, -.7f, .7f) - tiltY) * smooth;
        night += ((dark ? 1f : 0f) - night) * Math.min(1f, dt * 1.5f);
        tap = Math.max(0f, tap - dt * 1.3f);
    }
    boolean transitioning() { return elapsed < 1f || ambientTime < 1f; }
    static float smooth(float value){return value*value*(3-2*value);}
    static float clamp(float value, float min, float max) {
        return Math.max(min, Math.min(max, value));
    }
}
