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
    ClipPanel panel;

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
        WebView.setWebContentsDebuggingEnabled(true); // 개발 중 폰에서 화면 상태 확인용(배포 전 끔)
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
        if (panel != null) panel.hide();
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
        @JavascriptInterface public void save(String text) { main.post(() -> { Prefs.add(YomiService.this, text); if (panel != null && panel.shown) panel.show(Prefs.list(YomiService.this), -1); }); }
        /** 지금 글자를 쓰던 입력칸의 화면 위치("l,t,r,b" px). 없으면 빈 문자열. */
        @JavascriptInterface public String inputRect() {
            AccessibilityNodeInfo n = focusedInput();
            if (n == null) return "";
            Rect r = new Rect(); n.getBoundsInScreen(r);
            return r.left + "," + r.top + "," + r.right + "," + r.bottom + "," + Math.round(caretX(n, r));
        }
        /** 운석이 부서져 글자가 될 때: 입력칸에 글자를 넣는다(안 되면 클립보드에 복사). */
        @JavascriptInterface public String debug() { return lastDebug; }
        /** 기억한 꽃 목록 창(안드로이드 창) 열기·닫기·흐리게 */
        @JavascriptInterface public void panel(boolean on) { main.post(() -> { if (!on) { if (panel != null) panel.hide(); return; } if (panel == null) panel = new ClipPanel(YomiService.this, wm, new ClipPanel.Host() { public void pick(String t) { js("Yomi.pick(" + q(t) + ")"); } public void close() { js("Yomi.closeClip()"); } public void remove(String t) { Prefs.remove(YomiService.this, t); sendClips(); panel.show(Prefs.list(YomiService.this), -1); } }); AccessibilityNodeInfo n = focusedInput(); int top = -1; if (n != null) { Rect r = new Rect(); n.getBoundsInScreen(r); top = r.top; } panel.show(Prefs.list(YomiService.this), top); }); }
        @JavascriptInterface public void panelDim(boolean on) { main.post(() -> { if (panel != null) panel.dim(on); }); }
        @JavascriptInterface public void paste(String text) { main.post(() -> insert(text)); }
        /** 세 번 터치 메뉴: 설정 화면 열기 */
        @JavascriptInterface public void openSettings() { main.post(() -> { android.content.Intent i = new android.content.Intent(YomiService.this, MainActivity.class); i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(i); }); }
        /** 세 번 터치 메뉴: 요미 끄기(화면·타이머·터치 창 모두 정리) */
        @JavascriptInterface public void turnOff() { main.post(() -> exitThenHide()); }
        /** 퇴장 연출이 끝나면 창 정리 */
        @JavascriptInterface public void exitDone() { main.post(() -> { exiting = false; Prefs.on(YomiService.this, false); hide(); }); }
    }

    void applyScale() { js("Yomi.scale(" + Prefs.scale(this) + ")"); }
    void sendClips() { js("Yomi.clips(" + q(Prefs.list(this).toString()) + ")"); }

    // ---------- 글자 선택 감지 ----------
    @Override public void onAccessibilityEvent(AccessibilityEvent e) {
        if (web == null) return;
        int type = e.getEventType();
        // 안드로이드 기본 글자 메뉴의 '복사'·'잘라내기'를 누르면 방금 고른 글을 요미가 꽃으로 기억(저장 동작)
        if (type == AccessibilityEvent.TYPE_VIEW_CLICKED && lastSelText != null && !getPackageName().contentEquals(e.getPackageName() == null ? "" : e.getPackageName())) {
            String label = (e.getText().isEmpty() ? "" : String.valueOf(e.getText().get(0))) + (e.getContentDescription() == null ? "" : e.getContentDescription());
            if (label.contains("복사") || label.contains("잘라내기") || label.equalsIgnoreCase("copy") || label.equalsIgnoreCase("cut")) { String keep = lastSelText; lastSelText = null; remember(keep); return; }
        }
        if (type == AccessibilityEvent.TYPE_VIEW_FOCUSED || type == AccessibilityEvent.TYPE_VIEW_CLICKED) {
            AccessibilityNodeInfo s = e.getSource();
            if (s != null && s.isEditable()) lastInput = s;
        }
        // 홈으로 나가거나 다른 화면으로 바뀌면 글자 선택은 끝난 것: 달빛 바로 끄기
        // (글자 메뉴 팝업도 화면 바뀜으로 오므로) 조금 뒤에 고른 글자가 아직 선택돼 있는지 확인하고, 풀렸을 때만 끔
        if (type == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED && selecting && !getPackageName().contentEquals(e.getPackageName() == null ? "" : e.getPackageName())) { main.postDelayed(() -> { if (selecting && !stillSelected()) { selecting = false; lastSelText = null; js("Yomi.selCancel()"); } }, 350); return; }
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
            selecting = true; lastSelText = text; selNode = node;
            js("Yomi.sel(" + q(text) + "," + r.left / k + "," + r.top / k + "," + r.right / k + "," + r.bottom / k + ")");
        } else if (selecting) {
            selecting = false;
            main.postDelayed(() -> { if (!selecting) js("Yomi.selEnd()"); }, 250); // 복사·잘라내기 클릭이 먼저 처리되게 조금 늦춤
        }
    }

    String lastDebug = "", lastSelText;
    AccessibilityNodeInfo selNode;
    /** 고른 글자가 아직 선택돼 있나(앱을 떠났거나 선택이 풀리면 false) */
    boolean stillSelected() {
        try { if (selNode != null && selNode.refresh() && selNode.isVisibleToUser() && selNode.getTextSelectionEnd() > selNode.getTextSelectionStart()) return true; } catch (RuntimeException ignored) {}
        AccessibilityNodeInfo f = focusedInput();
        return f != null && f.getTextSelectionEnd() > f.getTextSelectionStart();
    }
    /** 고른 글자들의 화면 위치. 글자별 위치를 앱이 알려 주면 그대로, 아니면 입력칸 글자 크기로 앞 글자 폭을 재서 계산(칸 전체로 가지 않게). */
    Rect selectionRect(AccessibilityNodeInfo node, int from, int to) {
        Rect out = new Rect();
        if (node == null) { out.set(200, 600, 900, 660); return out; }
        Rect box = new Rect(); node.getBoundsInScreen(box);
        lastDebug = "";
        RectF u = charRects(node, from, Math.min(to - from, 120));
        if (u == null) { AccessibilityNodeInfo f = focusedInput(); if (f != null) { lastDebug += " |focused:"; u = charRects(f, from, Math.min(to - from, 120)); } }
        if (u != null) { out.set((int) u.left, (int) u.top, (int) u.right, (int) u.bottom); lastDebug = "char"; return out; }
        // 추정: 입력칸 안 글자 기준선(세로 가운데), 가로는 글자 폭으로
        CharSequence all = node.getText();
        float[] xs = estimateX(node, box, all, from, to);
        int h = Math.round(box.height() * .42f);
        out.set(Math.round(xs[0]), box.centerY() - h / 2, Math.round(xs[1]), box.centerY() + h / 2);
        lastDebug = "estimate" + lastDebug + " box=" + box.toShortString();
        return out;
    }

    RectF charRects(AccessibilityNodeInfo node, int from, int len) {
        if (len <= 0) return null;
        try {
            Bundle args = new Bundle();
            args.putInt(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_ARG_START_INDEX, from);
            args.putInt(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_ARG_LENGTH, len);
            boolean ok = node.refreshWithExtraData(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_KEY, args);
            Bundle ex = node.getExtras();
            Parcelable[] rects = ex.getParcelableArray(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_KEY);
            if (rects == null) { Object o = ex.get(AccessibilityNodeInfo.EXTRA_DATA_TEXT_CHARACTER_LOCATION_KEY); lastDebug += " keys=" + ex.keySet() + " type=" + (o == null ? "null" : o.getClass().getName()); if (o instanceof Parcelable[]) rects = (Parcelable[]) o; else if (o instanceof java.util.List) rects = ((java.util.List<?>) o).toArray(new Parcelable[0]); }
            int nul = 0; if (rects != null) for (Parcelable p : rects) if (p == null) nul++;
            lastDebug += " refresh=" + ok + " rects=" + (rects == null ? -1 : rects.length) + " null=" + nul + " first=" + (rects != null && rects.length > 0 ? rects[0] : null);
            if (rects == null) return null;
            RectF u = null;
            for (Parcelable p : rects) if (p instanceof RectF) { RectF f = (RectF) p; if (f.width() <= 0) continue; if (u == null) u = new RectF(f); else u.union(f); }
            return u != null && u.width() > 1 ? u : null;
        } catch (RuntimeException e) { return null; }
    }

    /** 입력칸 글자 크기(약 16sp)로 앞부분 글자 폭을 재서 from~to의 가로 위치를 추정. */
    float[] estimateX(AccessibilityNodeInfo node, Rect box, CharSequence all, int from, int to) {
        android.graphics.Paint paint = new android.graphics.Paint();
        float size = textSizePx(node);
        paint.setTextSize(size > 0 ? size : Math.min(box.height() * .42f, 17 * getResources().getDisplayMetrics().scaledDensity));
        float pad = 16 * getResources().getDisplayMetrics().density;
        String s = all == null ? "" : all.toString();
        float a = box.left + pad + paint.measureText(s, 0, Math.max(0, Math.min(from, s.length())));
        float b = box.left + pad + paint.measureText(s, 0, Math.max(0, Math.min(to, s.length())));
        return new float[]{Math.min(a, box.right - 10), Math.max(Math.min(b, box.right), Math.min(a, box.right - 10) + 10)};
    }

    /** 앱이 알려 주는 실제 글자 크기(px). 모르면 0. */
    float textSizePx(AccessibilityNodeInfo node) {
        if (Build.VERSION.SDK_INT < 30) return 0;
        try {
            node.refreshWithExtraData(AccessibilityNodeInfo.EXTRA_DATA_RENDERING_INFO_KEY, new Bundle());
            AccessibilityNodeInfo.ExtraRenderingInfo info = node.getExtraRenderingInfo();
            float sz = info == null ? 0 : info.getTextSizeInPx();
            lastDebug += " size=" + sz + " extras=" + node.getAvailableExtraData();
            return sz;
        } catch (RuntimeException e) { lastDebug += " sizeErr"; return 0; }
    }

    /** 붙여 넣을 글자가 들어갈 자리(커서)의 가로 위치(px). */
    float caretX(AccessibilityNodeInfo n, Rect box) {
        CharSequence t = n.isShowingHintText() ? null : n.getText();
        // 글자를 선택해 둔 채면 붙여넣기가 선택 부분을 지우고 그 '시작' 자리에 들어가므로 시작 자리 기준
        int a = n.getTextSelectionStart(), c = n.getTextSelectionEnd(); if (t == null || t.length() == 0) return box.left + 16 * getResources().getDisplayMetrics().density;
        if (a >= 0 && c > a && a < t.length()) { RectF s0 = charRects(n, a, 1); if (s0 != null) return s0.left; return estimateX(n, box, t, a, a)[0]; }
        if (c < 0 || c > t.length()) c = t.length();
        RectF r = c > 0 ? charRects(n, c - 1, 1) : null;
        if (r != null) return r.right + 2;
        return estimateX(n, box, t, c, c)[0];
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
    boolean exiting;
    /** 끄기: 퇴장 연출(달빛 계단) 뒤에 창을 닫음. 연출이 안 끝나도 5초 뒤엔 닫음 */
    void exitThenHide() { Prefs.on(this, false); if (web == null || !ready) { hide(); return; } exiting = true; js("Yomi.exit()"); main.postDelayed(() -> { if (exiting) { exiting = false; hide(); } }, 5000); }
    void setOn(boolean on) { if (on) show(); else exitThenHide(); }
}
