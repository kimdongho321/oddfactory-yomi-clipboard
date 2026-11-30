package com.oddfactory.yomi;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.provider.Settings;
import android.text.TextUtils;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

/** 설정 화면: 접근성 켜기 안내, 요미 보이기/숨기기, 저장 목록 비우기, 현재 버전 표시. */
public final class MainActivity extends Activity {
    TextView status; Button access, toggle;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        int pad = dp(20);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(pad, dp(48), pad, pad);
        col.setBackgroundColor(Color.parseColor("#221f3d"));

        TextView title = text("요미 클립보드", 26, true); col.addView(title);
        TextView desc = text("글자를 고르면 요미가 달빛으로 비추고, 요미를 누르면 달바라기 꽃으로 기억해요. 요미를 두 번 누르면 꽃밭이 열리고, 꽃을 고르면 지금 쓰던 입력칸에 운석으로 글자를 넣어 줘요.", 15, false);
        desc.setPadding(0, dp(10), 0, dp(18)); col.addView(desc);

        status = text("", 15, false); status.setPadding(0, 0, 0, dp(12)); col.addView(status);
        access = button("접근성에서 요미 켜기", v -> startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))); col.addView(access);
        toggle = button("", v -> { boolean next = !Prefs.on(this); Prefs.on(this, next); YomiService s = YomiService.current; if (s != null) s.setOn(next); refresh(); }); col.addView(toggle);
        col.addView(button("기억한 글 모두 지우기", v -> { Prefs.clear(this); YomiService s = YomiService.current; if (s != null) s.sendClips(); refresh(); }));

        String ver = "현재 " + versionName();
        TextView version = text(ver, 13, false); version.setPadding(0, dp(24), 0, 0); version.setAlpha(.7f); col.addView(version);
        setContentView(col);
    }

    @Override protected void onResume() { super.onResume(); refresh(); }

    void refresh() {
        boolean enabled = serviceEnabled();
        status.setText(enabled ? "접근성: 켜짐 ✓  (기억한 글 " + Prefs.list(this).length() + "개)" : "접근성: 꺼짐 — 아래 버튼을 눌러 '요미 클립보드'를 켜 주세요.");
        access.setText(enabled ? "접근성 설정 열기" : "접근성에서 요미 켜기");
        toggle.setEnabled(enabled);
        toggle.setText(Prefs.on(this) ? "요미 숨기기" : "요미 보이기");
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
    TextView text(String s, int sp, boolean bold) { TextView t = new TextView(this); t.setText(s); t.setTextSize(sp); t.setTextColor(Color.parseColor("#efeaff")); if (bold) t.setTypeface(null, android.graphics.Typeface.BOLD); return t; }
    Button button(String s, android.view.View.OnClickListener l) {
        Button btn = new Button(this); btn.setText(s); btn.setAllCaps(false); btn.setTextColor(Color.parseColor("#14102a")); btn.setTextSize(16);
        GradientDrawable bg = new GradientDrawable(); bg.setColor(Color.parseColor("#b8a6ff")); bg.setCornerRadius(dp(14)); btn.setBackground(bg);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, dp(52)); lp.topMargin = dp(10); btn.setLayoutParams(lp);
        btn.setOnClickListener(l); btn.setGravity(Gravity.CENTER); return btn;
    }
}
