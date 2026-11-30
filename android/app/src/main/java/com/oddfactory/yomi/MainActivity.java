package com.oddfactory.yomi;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ComponentName;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import java.io.InputStream;

/**
 * 설정 화면(메이플체): 요미 켜기/숨기기(가장 크게), 크기 조절, 접근성 권한 안내, 업데이트 확인(현재 버전 표시),
 * 기억한 글 지우기, 글꼴 이용 고지, 종료.
 */
public final class MainActivity extends Activity {
    static final int BG = Color.parseColor("#221f3d"), PANEL = Color.parseColor("#2f2a55"), INK = Color.parseColor("#f2eeff"), ACCENT = Color.parseColor("#b8a6ff");
    Typeface light, bold;
    TextView status, sizeValue;
    Button run;
    com.oddfactory.update.UpdateCheck updates;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        try { light = Typeface.createFromAsset(getAssets(), "fonts/Maplestory-Light.ttf"); bold = Typeface.createFromAsset(getAssets(), "fonts/Maplestory-Bold.ttf"); }
        catch (RuntimeException e) { light = Typeface.DEFAULT; bold = Typeface.DEFAULT_BOLD; }
        updates = new com.oddfactory.update.UpdateCheck(this, this::font);
        getWindow().setStatusBarColor(BG); getWindow().setNavigationBarColor(BG);

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(dp(20), dp(36), dp(20), dp(28));
        ScrollView scroll = new ScrollView(this); scroll.setBackgroundColor(BG); scroll.addView(col);

        col.addView(text("요미 클립보드", 26, true));
        TextView sub = text("고른 글을 달바라기 꽃으로 기억하고, 운석으로 입력칸에 넣어 줘요.", 14, false); sub.setAlpha(.85f); sub.setPadding(0, dp(6), 0, dp(14)); col.addView(sub);

        status = text("", 14, false); status.setPadding(0, 0, 0, dp(10)); col.addView(status);
        // 실행 버튼: 가장 크고 눈에 띄게
        run = button("", true, v -> onRun()); col.addView(run, big());

        // 크기 조절(기본 70%)
        LinearLayout size = panel(col, "요미 크기");
        sizeValue = text("", 14, false); size.addView(sizeValue);
        SeekBar bar = new SeekBar(this); bar.setMax(100); bar.setProgress(Prefs.scale(this) - 50);
        bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(SeekBar s, int p, boolean user) { int v = p + 50; sizeValue.setText(v + "%"); if (user) { Prefs.scale(MainActivity.this, v); YomiService sv = YomiService.current; if (sv != null) sv.applyScale(); } }
            public void onStartTrackingTouch(SeekBar s) {}
            public void onStopTrackingTouch(SeekBar s) {}
        });
        sizeValue.setText(Prefs.scale(this) + "%"); size.addView(bar);
        // 사용법(짧게)
        LinearLayout how = panel(col, "사용법");
        how.addView(text("· 글자를 고르면 요미가 달빛으로 비춰요.\n· 그때 요미를 한 번 누르면 꽃으로 기억해요.\n· 요미를 두 번 누르면 꽃밭이 열리고, 꽃을 고르면 지금 쓰던 입력칸에 운석으로 글자를 넣어요.\n· 세 번 누르면 설정·끄기 메뉴가 나와요.\n· 길게 누른 채 끌면 볼을 잡아당기며 옮길 수 있어요.\n· 글자 선택 메뉴의 '요미에게 기억시키기'로도 기억시킬 수 있어요.", 14, false));

        col.addView(button("권한 안내", false, v -> permissionGuide()), normal());
        col.addView(button("업데이트 확인 (현재 " + versionName() + ")", false, v -> updates.checkNow()), normal());
        col.addView(button("기억한 글 모두 지우기", false, v -> confirmClear()), normal());
        col.addView(button("글꼴 이용 고지", false, v -> fontNotice()), normal());
        col.addView(button("종료 (요미 끄고 닫기)", false, v -> quit()), normal());

        TextView ver = text("현재 " + versionName(), 12, false); ver.setAlpha(.6f); ver.setPadding(0, dp(18), 0, 0); ver.setGravity(Gravity.CENTER); col.addView(ver);
        setContentView(scroll);
    }

    @Override protected void onResume() { super.onResume(); updates.resume(); refresh(); }
    @Override protected void onPause() { updates.pause(); super.onPause(); }
    @Override protected void onDestroy() { updates.destroy(); super.onDestroy(); }
    @Override protected void onActivityResult(int req, int res, Intent data) { super.onActivityResult(req, res, data); updates.onActivityResult(req); }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) updates.onWindowFocus(); }

    void refresh() {
        boolean on = serviceEnabled();
        if (!on) { status.setText("접근성이 꺼져 있어요. 아래 버튼으로 '요미 클립보드'를 켜 주세요."); run.setText("요미 켜기 (접근성 설정 열기)"); return; }
        status.setText("기억한 글 " + Prefs.list(this).length() + "개");
        run.setText(Prefs.on(this) && YomiService.current != null && YomiService.current.web != null ? "요미 숨기기" : "요미 보이기");
    }

    void onRun() {
        if (!serviceEnabled()) { permissionGuide(); return; }
        boolean next = !(Prefs.on(this) && YomiService.current != null && YomiService.current.web != null);
        Prefs.on(this, next);
        YomiService s = YomiService.current; if (s != null) s.setOn(next);
        refresh();
        if (next) { /* 사용자 지시 2026-12-01: 요미 보이기 → 앱 서랍이 아니라 홈 화면으로. 홈 버튼을 누른 것과 같게, 서랍이 남으면 한 번 더 */
            if (s != null) {
                s.performGlobalAction(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_HOME);
                final YomiService ss = s;
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> ss.performGlobalAction(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_HOME), 450);
            } else {
                android.content.Intent home = new android.content.Intent(android.content.Intent.ACTION_MAIN);
                home.addCategory(android.content.Intent.CATEGORY_HOME);
                home.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK);
                try { startActivity(home); } catch (Exception e) { moveTaskToBack(true); }
            }
        }
    }

    void permissionGuide() {
        dialog("권한 안내",
                "요미 클립보드는 '접근성' 권한 하나만 써요.\n\n" +
                "· 홈 화면 위에 요미를 띄워요.\n· 지금 고른 글자와 그 위치를 알아채 달빛으로 비춰요.\n· 꽃을 고르면 지금 쓰던 입력칸에 글자를 넣어요.\n\n" +
                "고른 글과 기억한 꽃은 이 폰 안에만 저장하고 밖으로 보내지 않아요. 비밀번호 칸은 읽지 않아요.\n\n" +
                "켜는 법: 설정 → 접근성 → 설치된 앱 → 요미 클립보드 → 켜기.\n" +
                "'제한된 설정' 안내가 나오면: 설정 → 애플리케이션 → 요미 클립보드 → 오른쪽 위 ⋮ → '제한된 설정 허용' 후 다시 켜 주세요.",
                "접근성 설정 열기", () -> startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)),
                "앱 정보", () -> startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName()))));
    }

    void confirmClear() {
        dialog("기억한 글 지우기", "기억한 꽃(글) " + Prefs.list(this).length() + "개를 모두 지울까요? 되돌릴 수 없어요.", "지우기", () -> { Prefs.clear(this); YomiService s = YomiService.current; if (s != null) s.sendClips(); refresh(); }, "취소", null);
    }

    void fontNotice() {
        String body;
        try (InputStream in = getAssets().open("licenses/Maplestory-LICENSE.txt")) { body = new String(in.readAllBytes(), "UTF-8"); }
        catch (Exception e) { body = "메이플스토리 서체(넥슨) 사용"; }
        dialog("글꼴 이용 고지", "이 앱의 글꼴은 넥슨 메이플스토리 서체(Light/Bold)입니다.\n\n" + body, "닫기", null, null, null);
    }

    void quit() { Prefs.on(this, false); YomiService s = YomiService.current; if (s != null) s.exitThenHide(); finishAndRemoveTask(); }

    // ---------- 꾸밈(메이플체·둥근 패널·굵은 테두리) ----------
    void dialog(String title, String msg, String ok, Runnable okRun, String other, Runnable otherRun) {
        AlertDialog.Builder bd = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle(title).setMessage(msg).setPositiveButton(ok, (d, w) -> { if (okRun != null) okRun.run(); });
        if (other != null) bd.setNegativeButton(other, (d, w) -> { if (otherRun != null) otherRun.run(); });
        AlertDialog d = bd.show();
        View root = d.getWindow().getDecorView(); font(root);
    }
    void font(View v) {
        if (v instanceof TextView) { TextView t = (TextView) v; t.setTypeface(t.getTypeface() != null && t.getTypeface().isBold() || v instanceof Button ? bold : light); }
        if (v instanceof ViewGroup) { ViewGroup g = (ViewGroup) v; for (int i = 0; i < g.getChildCount(); i++) font(g.getChildAt(i)); }
    }
    LinearLayout panel(LinearLayout col, String title) {
        LinearLayout p = new LinearLayout(this); p.setOrientation(LinearLayout.VERTICAL); p.setPadding(dp(16), dp(12), dp(16), dp(12));
        GradientDrawable g = new GradientDrawable(); g.setColor(PANEL); g.setCornerRadius(dp(18)); g.setStroke(dp(3), ACCENT); p.setBackground(g);
        TextView t = text(title, 16, true); t.setPadding(0, 0, 0, dp(6)); p.addView(t);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2); lp.topMargin = dp(14); col.addView(p, lp); return p;
    }
    LinearLayout.LayoutParams big() { LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, dp(72)); lp.topMargin = dp(4); return lp; }
    LinearLayout.LayoutParams normal() { LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, dp(52)); lp.topMargin = dp(10); return lp; }
    TextView text(String s, int sp, boolean b) { TextView t = new TextView(this); t.setText(s); t.setTextSize(sp); t.setTextColor(INK); t.setTypeface(b ? bold : light); t.setLineSpacing(0, 1.2f); return t; }
    Button button(String s, boolean primary, View.OnClickListener l) {
        Button btn = new Button(this); btn.setText(s); btn.setAllCaps(false); btn.setTypeface(bold); btn.setTextSize(primary ? 20 : 16);
        btn.setTextColor(primary ? Color.parseColor("#14102a") : INK);
        GradientDrawable g = new GradientDrawable(); g.setColor(primary ? ACCENT : PANEL); g.setCornerRadius(dp(18)); g.setStroke(dp(3), ACCENT); btn.setBackground(g);
        btn.setOnClickListener(l); return btn;
    }
    boolean serviceEnabled() {
        String list = Settings.Secure.getString(getContentResolver(), Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES);
        if (list == null) return false;
        String me = new ComponentName(this, YomiService.class).flattenToString();
        TextUtils.SimpleStringSplitter sp = new TextUtils.SimpleStringSplitter(':'); sp.setString(list);
        for (String s : sp) if (s.equalsIgnoreCase(me)) return true;
        return false;
    }
    String versionName() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return "?"; } }
    int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }
}
