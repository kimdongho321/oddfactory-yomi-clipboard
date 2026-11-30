package com.oddfactory.yomi;

import android.accessibilityservice.AccessibilityService;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.Parcelable;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import org.json.JSONArray;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/**
 * 요미를 화면 위에 띄우는 접근성 서비스.
 * - 화면 전체 투명 창(터치 통과)에 웹 화면(assets/web/index.html?app=1)을 그대로 그린다.
 * - 요미가 있는 자리에만 작은 터치 창을 따로 놓는다(그 밖은 아래 앱이 그대로 터치를 받음).
 * - 글자 선택을 알아채 화면에 알려 주고(달빛 비추기), 붙여넣기 때는 지금 쓰던 입력칸에 글자를 넣는다.
 */
public final class YomiService extends AccessibilityService {
    static final String HOST = "app.yomi.local";
    static volatile YomiService current;

    final Handler main = new Handler(Looper.getMainLooper());
    WindowManager wm;
    WebView web;
    View touch;
    WindowManager.LayoutParams webLp, touchLp;
    boolean ready, selecting;
    AccessibilityNodeInfo lastInput;
    String pendingRemember;

    @Override protected void onServiceConnected() {
        current = this;
        wm = (WindowManager) getSystemService(WINDOW_SERVICE);
        if (Prefs.on(this)) show();
    }

    @Override public void onDestroy() { hide(); current = null; super.onDestroy(); }
    @Override public void onInterrupt() {}

    // ---------- 창 ----------
    @android.annotation.SuppressLint({"SetJavaScriptEnabled", "ClickableViewAccessibility"})
    void show() {
        if (web != null) return;
        web = new WebView(this);
        web.setBackgroundColor(Color.TRANSPARENT);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        web.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.addJavascriptInterface(new Bridge(), "AndroidYomi");
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return asset(r.getUrl()); }
            @Override public void onPageFinished(WebView v, String url) { ready = true; sendClips(); applyScale(); if (pendingRemember != null) { remember(pendingRemember); pendingRemember = null; } }
        });
        webLp = base(WindowManager.LayoutParams.MATCH_PARENT, WindowManager.LayoutParams.MATCH_PARENT);
        webLp.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;
        wm.addView(web, webLp);

        touch = new View(this);
        // 짧게 누름 = 터치(횟수는 화면 쪽에서 셈), 길게 누른 뒤 움직임 = 요미 옮기기
        final float density = getResources().getDisplayMetrics().density;
        final float[] down = new float[2]; final boolean[] drag = new boolean[1]; final boolean[] moved = new boolean[1];
        final Runnable longPress = () -> { drag[0] = true; js("Yomi.dragStart()"); };
        touch.setOnTouchListener((v, e) -> {
            switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN: down[0] = e.getRawX(); down[1] = e.getRawY(); drag[0] = false; moved[0] = false; main.postDelayed(longPress, 420); break;
                case MotionEvent.ACTION_MOVE: {
                    float dx = e.getRawX() - down[0], dy = e.getRawY() - down[1];
                    if (!drag[0] && Math.hypot(dx, dy) > 12 * density) { moved[0] = true; main.removeCallbacks(longPress); }
                    if (drag[0]) js("Yomi.dragMove(" + dx / density + "," + dy / density + ")");
                    break;
                }
                case MotionEvent.ACTION_UP: main.removeCallbacks(longPress); if (drag[0]) js("Yomi.dragEnd()"); else if (!moved[0]) js("Yomi.tap()"); drag[0] = false; break;
                case MotionEvent.ACTION_CANCEL: main.removeCallbacks(longPress); if (drag[0]) js("Yomi.dragEnd()"); drag[0] = false; break;
            }
            return true;
        });
        touchLp = base(1, 1);
        touchLp.alpha = 1f;
        wm.addView(touch, touchLp);
        web.loadUrl("https://" + HOST + "/web/index.html?app=1");
    }

    WindowManager.LayoutParams base(int w, int h) {
        WindowManager.LayoutParams lp = new WindowManager.LayoutParams(w, h,
                WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                        | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN
                        | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS
                        | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
                PixelFormat.TRANSLUCENT);
        lp.gravity = Gravity.TOP | Gravity.LEFT;
        if (Build.VERSION.SDK_INT >= 28) lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        return lp;
    }

    void hide() {
        try { if (web != null) { wm.removeViewImmediate(web); web.destroy(); } } catch (RuntimeException ignored) {}
        try { if (touch != null) wm.removeViewImmediate(touch); } catch (RuntimeException ignored) {}
        web = null; touch = null; ready = false;
    }

    WebResourceResponse asset(Uri u) {
        String p = u.getPath();
        if (!"https".equals(u.getScheme()) || !HOST.equals(u.getHost()) || p == null || p.contains("..") || p.contains("\\"))
            return resp(403, "text/plain", new ByteArrayInputStream(new byte[0]));
        if (p.equals("/favicon.ico")) return resp(204, "image/x-icon", new ByteArrayInputStream(new byte[0]));
        try { return resp(200, mime(p), getAssets().open(p.substring(1))); }
        catch (IOException e) { return resp(404, "text/plain", new ByteArrayInputStream(new byte[0])); }
    }
    static WebResourceResponse resp(int code, String type, InputStream in) {
        Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-store");
        return new WebResourceResponse(type, type.startsWith("text/") ? "UTF-8" : null, code, code == 200 ? "OK" : "No", h, in);
    }
    static String mime(String p) {
        return p.endsWith(".html") ? "text/html" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".png") ? "image/png" : p.endsWith(".json") ? "application/json" : p.endsWith(".ttf") ? "font/ttf" : "text/plain";
    }

    void js(String code) { if (web != null && ready) main.post(() -> { if (web != null) web.evaluateJavascript(code, null); }); }
    static String q(String s) { return org.json.JSONObject.quote(s == null ? "" : s); }

    // ---------- 웹 → 안드로이드 ----------
    final class Bridge {
        /** 요미가 있는 자리(CSS px)에 터치 창을 옮긴다. */
        @JavascriptInterface public void bounds(String csv, double dpr) {
            main.post(() -> {
                if (touch == null || csv == null) return;
                String[] v = csv.split(",");
                if (v.length != 4) return;
                try {
                    int l = (int) (Double.parseDouble(v[0]) * dpr), t = (int) (Double.parseDouble(v[1]) * dpr);
                    int r = (int) (Double.parseDouble(v[2]) * dpr), b = (int) (Double.parseDouble(v[3]) * dpr);
                    touchLp.x = l; touchLp.y = t; touchLp.width = Math.max(1, r - l); touchLp.height = Math.max(1, b - t);
                    wm.updateViewLayout(touch, touchLp);
                } catch (RuntimeException ignored) {}
            });
        }
        /** 꽃밭(클립보드)을 연 동안만 화면 전체가 터치를 받는다. */
        @JavascriptInterface public void touchAll(boolean all) {
            main.post(() -> {
                if (web == null) return;
                if (all) webLp.flags &= ~WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;
                else webLp.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;
                wm.updateViewLayout(web, webLp);
            });
        }
        @JavascriptInterface public void save(String text) { main.post(() -> Prefs.add(YomiService.this, text)); }
        /** 지금 글자를 쓰던 입력칸의 화면 위치("l,t,r,b" px). 없으면 빈 문자열. */
        @JavascriptInterface public String inputRect() {
            AccessibilityNodeInfo n = focusedInput();
            if (n == null) return "";
            Rect r = new Rect(); n.getBoundsInScreen(r);
            return r.left + "," + r.top + "," + r.right + "," + r.bottom;
        }
        /** 운석이 부서져 글자가 될 때: 입력칸에 글자를 넣는다(안 되면 클립보드에 복사). */
        @JavascriptInterface public void paste(String text) { main.post(() -> insert(text)); }
        /** 세 번 터치 메뉴: 설정 화면 열기 */
        @JavascriptInterface public void openSettings() { main.post(() -> { android.content.Intent i = new android.content.Intent(YomiService.this, MainActivity.class); i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(i); }); }
        /** 세 번 터치 메뉴: 요미 끄기(화면·타이머·터치 창 모두 정리) */
        @JavascriptInterface public void turnOff() { main.post(() -> { Prefs.on(YomiService.this, false); hide(); }); }
    }

    void applyScale() { js("Yomi.scale(" + Prefs.scale(this) + ")"); }
    void sendClips() { js("Yomi.clips(" + q(Prefs.list(this).toString()) + ")"); }

    // ---------- 글자 선택 감지 ----------
    @Override public void onAccessibilityEvent(AccessibilityEvent e) {
        if (web == null) return;
        int type = e.getEventType();
        if (type == AccessibilityEvent.TYPE_VIEW_FOCUSED || type == AccessibilityEvent.TYPE_VIEW_CLICKED) {
            AccessibilityNodeInfo s = e.getSource();
            if (s != null && s.isEditable()) lastInput = s;
        }
        if (type != AccessibilityEvent.TYPE_VIEW_TEXT_SELECTION_CHANGED) return;
        if (e.getPackageName() != null && getPackageName().contentEquals(e.getPackageName())) return;
        int from = e.getFromIndex(), to = e.getToIndex();
        AccessibilityNodeInfo node = e.getSource();
        CharSequence all = node != null && node.getText() != null ? node.getText() : (e.getText().isEmpty() ? null : e.getText().get(0));
        if (from >= 0 && to > from && all != null && to <= all.length()) {
            String text = all.subSequence(from, to).toString().trim();
            if (text.isEmpty()) return;
            Rect r = selectionRect(node, from, to);
            float k = getResources().getDisplayMetrics().density;
            selecting = true;
            js("Yomi.sel(" + q(text) + "," + r.left / k + "," + r.top / k + "," + r.right / k + "," + r.bottom / k + ")");
        } else if (selecting) {
            selecting = false;
            js("Yomi.selEnd()");
        }
    }

    /** 고른 글자들의 화면 위치. 글자별 위치를 못 얻으면 그 칸 전체. */
    Rect selectionRect(AccessibilityNodeInfo node, int from, int to) {
        Rect out = new Rect();
        if (node == null) { out.set(200, 600, 900, 660); return out; }
        node.getBoundsInScreen(out);
        try {
            int len = Math.min(to - from, 120);
            Bundle args = new Bundle();
            args.putInt(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_ARG_START_INDEX, from);
            args.putInt(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_ARG_LENGTH, len);
            if (node.refreshWithExtraData(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_KEY, args)) {
                Parcelable[] rects = node.getExtras().getParcelableArray(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_KEY);
                if (rects != null) {
                    RectF u = null;
                    for (Parcelable p : rects) if (p instanceof RectF) { RectF f = (RectF) p; if (u == null) u = new RectF(f); else u.union(f); }
                    if (u != null && u.width() > 1) out.set((int) u.left, (int) u.top, (int) u.right, (int) u.bottom);
                }
            }
        } catch (RuntimeException ignored) {}
        return out;
    }

    AccessibilityNodeInfo focusedInput() {
        AccessibilityNodeInfo root = getRootInActiveWindow();
        AccessibilityNodeInfo f = root == null ? null : root.findFocus(AccessibilityNodeInfo.FOCUS_INPUT);
        if (f != null && f.isEditable()) return f;
        if (lastInput != null && lastInput.refresh() && lastInput.isEditable()) return lastInput;
        return null;
    }

    void insert(String text) {
        ClipboardManager cb = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        cb.setPrimaryClip(ClipData.newPlainText("요미", text));
        AccessibilityNodeInfo n = focusedInput();
        boolean ok = false;
        if (n != null) {
            ok = n.performAction(AccessibilityNodeInfo.ACTION_PASTE);
            if (!ok) {
                CharSequence cur = n.isShowingHintText() ? "" : n.getText();
                Bundle a = new Bundle();
                a.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, (cur == null ? "" : cur) + text);
                ok = n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, a);
            }
        }
        if (!ok) Toast.makeText(this, "입력칸을 먼저 눌러 주세요. 글자는 복사해 두었어요.", Toast.LENGTH_SHORT).show();
    }

    // ---------- 글자 선택 메뉴 '요미에게 기억시키기' ----------
    void remember(String text) {
        if (!ready) { pendingRemember = text; return; }
        js("Yomi.remember(" + q(text) + ")");
    }

    // ---------- 켜기/끄기(설정 화면) ----------
    void setOn(boolean on) { if (on) show(); else hide(); }
}
