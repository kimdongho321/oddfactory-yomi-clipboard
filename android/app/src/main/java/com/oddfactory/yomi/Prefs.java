package com.oddfactory.yomi;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;

/** 설정·저장한 글(달바라기 꽃) 목록. 폰 안에만 보관한다. */
final class Prefs {
    static final int MAX = 30;
    static SharedPreferences p(Context c) { return c.getSharedPreferences("yomi", Context.MODE_PRIVATE); }
    static boolean on(Context c) { return p(c).getBoolean("on", true); }
    static void on(Context c, boolean v) { p(c).edit().putBoolean("on", v).apply(); }
    /** 요미 크기(%) 50~150 */
    static int scale(Context c) { return p(c).getInt("scale", 70); } // 기본값 70%(사용자 지시 2026-12-01), 설정에서 조절 가능
    static void scale(Context c, int v) { p(c).edit().putInt("scale", Math.max(50, Math.min(150, v))).apply(); }
    /** 목록 창 위치·크기 {x,y,w,h}(없으면 null) */
    static int[] panel(Context c) { SharedPreferences s = p(c); if (!s.contains("pw")) return null; return new int[]{s.getInt("px", 0), s.getInt("py", 0), s.getInt("pw", 600), s.getInt("ph", 500)}; }
    static void panel(Context c, int x, int y, int w, int h) { p(c).edit().putInt("px", x).putInt("py", y).putInt("pw", w).putInt("ph", h).apply(); }
    static JSONArray list(Context c) {
        try { return new JSONArray(p(c).getString("clips", "[]")); } catch (Exception e) { return new JSONArray(); }
    }
    static void add(Context c, String text) {
        if (text == null || text.trim().isEmpty()) return;
        JSONArray old = list(c), next = new JSONArray();
        next.put(text);
        for (int i = 0; i < old.length() && next.length() < MAX; i++) { String s = old.optString(i); if (!s.equals(text)) next.put(s); }
        p(c).edit().putString("clips", next.toString()).apply();
    }
    static void remove(Context c, String text) { JSONArray old = list(c), next = new JSONArray(); boolean done = false; for (int i = 0; i < old.length(); i++) { String s = old.optString(i); if (!done && s.equals(text)) { done = true; continue; } next.put(s); } p(c).edit().putString("clips", next.toString()).apply(); }
    static void clear(Context c) { p(c).edit().putString("clips", "[]").apply(); }
}
