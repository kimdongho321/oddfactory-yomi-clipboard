package com.oddfactory.yomi;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;

/**
 * 기억한 꽃(글) 목록 창. 안드로이드 기본 창으로 따로 띄워 창 밖 터치는 아래 앱이 그대로 받는다.
 * X로만 닫힘, 제목 줄을 끌면 이동, 오른쪽 아래 손잡이로 가로·세로 크기 조절(위치·크기 기억).
 */
final class ClipPanel {
    interface Host { void pick(String text); void close(); void remove(String text); }

    final Context c; final WindowManager wm; final Host host; final float d;
    final WindowManager.LayoutParams lp;
    final FrameLayout root; final LinearLayout list; final TextView title;
    Typeface light, bold; boolean shown;

    ClipPanel(Context c, WindowManager wm, Host host) {
        this.c = c; this.wm = wm; this.host = host; d = c.getResources().getDisplayMetrics().density;
        try { light = Typeface.createFromAsset(c.getAssets(), "fonts/Maplestory-Light.ttf"); bold = Typeface.createFromAsset(c.getAssets(), "fonts/Maplestory-Bold.ttf"); }
        catch (RuntimeException e) { light = Typeface.DEFAULT; bold = Typeface.DEFAULT_BOLD; }

        root = new FrameLayout(c);
        GradientDrawable bg = new GradientDrawable(); bg.setColor(Color.parseColor("#EE2b2748")); bg.setCornerRadius(18 * d); bg.setStroke((int) (3 * d), Color.parseColor("#b8a6ff"));
        root.setBackground(bg);
        LinearLayout col = new LinearLayout(c); col.setOrientation(LinearLayout.VERTICAL); col.setPadding(px(10), px(8), px(10), px(10));
        root.addView(col, new FrameLayout.LayoutParams(-1, -1));

        // 제목 줄(끌어서 이동) + X
        FrameLayout head = new FrameLayout(c);
        title = new TextView(c); title.setTypeface(bold); title.setTextSize(15); title.setTextColor(Color.parseColor("#f4f0ff")); title.setGravity(Gravity.CENTER);
        head.addView(title, new FrameLayout.LayoutParams(-1, px(36)));
        TextView x = new TextView(c); x.setText("✕"); x.setTextSize(15); x.setTextColor(Color.parseColor("#f4f0ff")); x.setGravity(Gravity.CENTER);
        GradientDrawable xb = new GradientDrawable(); xb.setShape(GradientDrawable.OVAL); xb.setColor(Color.parseColor("#3a3466")); xb.setStroke((int) (2 * d), Color.parseColor("#b8a6ff")); x.setBackground(xb);
        FrameLayout.LayoutParams xl = new FrameLayout.LayoutParams(px(32), px(32), Gravity.END | Gravity.CENTER_VERTICAL); head.addView(x, xl);
        // 잡는 곳 표시: 제목 줄 왼쪽 손잡이(이 줄을 끌면 이동)
        TextView handle = new TextView(c); handle.setText("⠿ 이동"); handle.setTypeface(light); handle.setTextSize(12); handle.setTextColor(Color.parseColor("#cfc4ff")); handle.setGravity(Gravity.CENTER_VERTICAL);
        head.addView(handle, new FrameLayout.LayoutParams(-2, px(36), Gravity.START | Gravity.CENTER_VERTICAL));
        x.setOnClickListener(v -> host.close());
        col.addView(head, new LinearLayout.LayoutParams(-1, px(36)));

        ScrollView sc = new ScrollView(c); list = new LinearLayout(c); list.setOrientation(LinearLayout.VERTICAL); sc.addView(list);
        col.addView(sc, new LinearLayout.LayoutParams(-1, 0, 1f));

        // 크기 조절 손잡이
        View grip = new View(c) {
            final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            { p.setColor(Color.parseColor("#b8a6ff")); }
            @Override protected void onDraw(android.graphics.Canvas cv) { float w = getWidth(), h = getHeight(); android.graphics.Path path = new android.graphics.Path(); path.moveTo(w, h * .2f); path.lineTo(w, h); path.lineTo(w * .2f, h); path.close(); cv.drawPath(path, p); p.setColor(Color.parseColor("#2b2748")); p.setStrokeWidth(2f * d); cv.drawLine(w * .55f, h * .92f, w * .92f, h * .55f, p); cv.drawLine(w * .75f, h * .92f, w * .92f, h * .75f, p); p.setColor(Color.parseColor("#b8a6ff")); }
        };
        root.addView(grip, new FrameLayout.LayoutParams(px(40), px(40), Gravity.END | Gravity.BOTTOM));

        int sw = c.getResources().getDisplayMetrics().widthPixels, sh = c.getResources().getDisplayMetrics().heightPixels;
        int[] saved = Prefs.panel(c);
        lp = new WindowManager.LayoutParams(saved != null ? saved[2] : (int) (sw * .66f), saved != null ? saved[3] : (int) (sh * .32f),
                WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                PixelFormat.TRANSLUCENT);
        lp.gravity = Gravity.TOP | Gravity.LEFT;
        lp.x = saved != null ? saved[0] : (int) (sw * .17f); lp.y = saved != null ? saved[1] : (int) (sh * .10f);
        if (Build.VERSION.SDK_INT >= 28) lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;

        drag(head, false); drag(grip, true);
    }

    int px(float dp) { return Math.round(dp * d); }

    /** 제목 줄 = 이동, 손잡이 = 크기 조절. 누르자마자 따라옴. */
    @android.annotation.SuppressLint("ClickableViewAccessibility")
    void drag(View v, boolean resize) {
        final float[] s = new float[4];
        v.setOnTouchListener((view, e) -> {
            int sw = c.getResources().getDisplayMetrics().widthPixels, sh = c.getResources().getDisplayMetrics().heightPixels;
            switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN: s[0] = e.getRawX(); s[1] = e.getRawY(); s[2] = resize ? lp.width : lp.x; s[3] = resize ? lp.height : lp.y; return true;
                case MotionEvent.ACTION_MOVE: {
                    float dx = e.getRawX() - s[0], dy = e.getRawY() - s[1];
                    if (resize) { lp.width = (int) Math.max(px(170), Math.min(sw - lp.x, s[2] + dx)); lp.height = (int) Math.max(px(120), Math.min(sh - lp.y, s[3] + dy)); }
                    else { lp.x = (int) Math.max(0, Math.min(sw - lp.width, s[2] + dx)); lp.y = (int) Math.max(0, Math.min(sh - px(60), s[3] + dy)); }
                    if (shown) wm.updateViewLayout(root, lp);
                    return true;
                }
                case MotionEvent.ACTION_UP: case MotionEvent.ACTION_CANCEL: Prefs.panel(c, lp.x, lp.y, lp.width, lp.height); return true;
            }
            return false;
        });
    }

    void show(JSONArray clips, int avoidTop) {
        title.setText("기억한 꽃 " + clips.length() + "송이");
        list.removeAllViews();
        Bitmap fl = null; try (java.io.InputStream in = c.getAssets().open("web/flower.png")) { fl = BitmapFactory.decodeStream(in); } catch (Exception ignored) {}
        if (clips.length() == 0) { TextView t = text("아직 기억한 글이 없어요. 글을 고르고 요미를 눌러 보세요.", false); t.setPadding(px(8), px(10), px(8), px(10)); list.addView(t); }
        for (int i = 0; i < clips.length(); i++) {
            final String s = clips.optString(i);
            LinearLayout row = new LinearLayout(c); row.setOrientation(LinearLayout.HORIZONTAL); row.setGravity(Gravity.CENTER_VERTICAL); row.setPadding(px(10), px(8), px(10), px(8));
            GradientDrawable rb = new GradientDrawable(); rb.setColor(Color.parseColor("#3a3466")); rb.setCornerRadius(14 * d); rb.setStroke((int) (2 * d), Color.parseColor("#6e5fc0")); row.setBackground(rb);
            if (fl != null) { ImageView im = new ImageView(c); im.setImageBitmap(fl); row.addView(im, new LinearLayout.LayoutParams(px(26), px(26))); }
            TextView t = text(s, false); t.setMaxLines(2); t.setEllipsize(TextUtils.TruncateAt.END); t.setPadding(px(10), 0, 0, 0);
            row.addView(t, new LinearLayout.LayoutParams(0, -2, 1f));
            // 줄 맨 오른쪽 X: 이 글 지우기
            TextView del = new TextView(c); del.setText("✕"); del.setTextSize(13); del.setTextColor(Color.parseColor("#f4f0ff")); del.setGravity(Gravity.CENTER);
            GradientDrawable db = new GradientDrawable(); db.setShape(GradientDrawable.OVAL); db.setColor(Color.parseColor("#2b2748")); db.setStroke((int) (1.5f * d), Color.parseColor("#8e7fe0")); del.setBackground(db);
            LinearLayout.LayoutParams dl = new LinearLayout.LayoutParams(px(26), px(26)); dl.leftMargin = px(8); row.addView(del, dl);
            del.setOnClickListener(v -> host.remove(s));
            row.setOnClickListener(v -> host.pick(s));
            LinearLayout.LayoutParams rl = new LinearLayout.LayoutParams(-1, -2); rl.topMargin = px(6); list.addView(row, rl);
        }
        // 처음 열 때(위치 기억 없음) 입력칸을 가리지 않게 그 위쪽으로
        if (Prefs.panel(c) == null && avoidTop > 0 && lp.y + lp.height > avoidTop - px(10)) { lp.y = Math.max(px(8), avoidTop - lp.height - px(12)); }
        root.setAlpha(1f);
        if (!shown) { wm.addView(root, lp); shown = true; } else wm.updateViewLayout(root, lp);
    }

    /** 붙여넣는 동안 흐리게 + 터치 통과 */
    void dim(boolean on) {
        if (!shown) return;
        root.setAlpha(on ? .18f : 1f);
        if (on) lp.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE; else lp.flags &= ~WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;
        wm.updateViewLayout(root, lp);
    }

    void hide() { if (shown) { try { wm.removeViewImmediate(root); } catch (RuntimeException ignored) {} shown = false; } }

    TextView text(String s, boolean b) { TextView t = new TextView(c); t.setText(s); t.setTextSize(14); t.setTextColor(Color.parseColor("#f4f0ff")); t.setTypeface(b ? bold : light); t.setLineSpacing(0, 1.2f); return t; }
}
