package com.oddfactory.yomi;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Toast;

/** 글자 선택 메뉴 '요미에게 기억시키기': 고른 글자를 요미에게 넘기고 바로 닫힌다. */
public final class RememberActivity extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        CharSequence text = getIntent().getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT);
        YomiService s = YomiService.current;
        if (text != null && text.length() > 0) {
            if (s != null && s.web != null) s.remember(text.toString());
            else { Prefs.add(this, text.toString()); Toast.makeText(this, "요미가 기억했어요(요미가 꺼져 있어 목록에만 넣었어요)", Toast.LENGTH_SHORT).show(); }
        }
        finish();
    }
}
