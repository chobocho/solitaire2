package com.chobocho.solitaire;


import android.app.AlertDialog;
import android.content.DialogInterface;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.JavascriptInterface;
import android.webkit.JsResult;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.activity.OnBackPressedCallback;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

public class MainActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // API 30 이상에서 decorView가 attach된 이후에 시스템 UI 숨김 실행
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            getWindow().setDecorFitsSystemWindows(false);
        }

        setContentView(R.layout.activity_main);
        keepGameInsideVisibleArea();
        initWebView();
        letGameHandleBack();
		
		if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            // DecorView가 attach된 후에 실행하도록 post() 사용
            getWindow().getDecorView().post(new Runnable() {
                @Override
                public void run() {
                    WindowInsetsController insetsController = getWindow().getInsetsController();
                    if (insetsController != null) {
                        insetsController.hide(WindowInsets.Type.statusBars() | WindowInsets.Type.navigationBars());
                        insetsController.setSystemBarsBehavior(
                                WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                        );
                    }
                }
            });
        } else {
            @SuppressWarnings("deprecation")
            int flags = View.SYSTEM_UI_FLAG_FULLSCREEN |
                    View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY;
            getWindow().getDecorView().setSystemUiVisibility(flags);
        }
    }

    /**
     * 카메라 구멍과 키보드가 게임 화면을 가리지 않도록 그만큼 WebView 영역을 줄인다.
     * 전체 화면(edge-to-edge)에서는 시스템이 창 크기를 줄여 주지 않으므로 직접 처리해야 한다.
     */
    private void keepGameInsideVisibleArea() {
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.root), (view, windowInsets) -> {
            Insets insets = windowInsets.getInsets(
                    WindowInsetsCompat.Type.displayCutout() | WindowInsetsCompat.Type.ime());
            view.setPadding(insets.left, insets.top, insets.right, insets.bottom);
            return WindowInsetsCompat.CONSUMED;
        });
    }

    /**
     * 뒤로 가기는 게임에 맡긴다. 게임은 기록을 몇 칸 쌓아 두고(웹 게임의 src/leave.ts), 한 칸 뒤로 가면
     * 열린 창을 닫거나 종료할지 묻는다. 쌓인 칸이 없으면(아직 한 번도 누르지 않았으면) 바로 닫는다.
     */
    private void letGameHandleBack() {
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                WebView webview = findViewById(R.id.gameview);
                if (webview.canGoBack()) {
                    webview.goBack();
                } else {
                    finish();
                }
            }
        });
    }

    /** 게임이 앱에 부탁하는 통로. 앱에 든 우리 페이지만 열므로 안전하다. */
    private class GameBridge {
        /** WebView 의 스레드에서 불린다. */
        @JavascriptInterface
        public void postMessage(String message) {
            if ("exit".equals(message)) {
                runOnUiThread(MainActivity.this::finish);
            }
        }
    }

    /** 앱을 닫은 뒤에 게임의 음악과 타이머가 남지 않도록 WebView 를 없앤다. */
    @Override
    protected void onDestroy() {
        WebView webview = findViewById(R.id.gameview);
        ((ViewGroup) webview.getParent()).removeView(webview);
        webview.destroy();
        super.onDestroy();
    }

    private void initWebView() {
        WebView webview = (WebView) findViewById(R.id.gameview);
        webview.getSettings().setJavaScriptEnabled(true);
        webview.getSettings().setDomStorageEnabled(true);
        webview.addJavascriptInterface(new GameBridge(), "SolitaireApp");
        webview.setWebViewClient(new WebViewClient() {
            /**
             * 게임의 "종료"는 window.close() 를 부르는데, 크로미움은 스크립트가 열지 않은 창을 닫아 주지 않는다
             * (onCloseWindow 도 오지 않는다). 그래서 그 함수를 앱을 닫는 것으로 바꿔 둔다.
             */
            @Override
            public void onPageFinished(WebView view, String url) {
                view.evaluateJavascript("window.close = function () { SolitaireApp.postMessage('exit'); };", null);
            }
        });
        webview.loadUrl("file:///android_asset/index.html");

        webview.setWebChromeClient(new WebChromeClient() {
        @Override
        public boolean onJsConfirm(WebView view, String url, String message, final JsResult result) {

            new AlertDialog.Builder(MainActivity.this)
                    .setTitle("Solitaire")
                    .setMessage(message)
                    .setPositiveButton(android.R.string.ok,
                            new DialogInterface.OnClickListener() {
                                public void onClick(DialogInterface dialog, int which) {
                                    result.confirm();
                                }
                            })
                    .setNegativeButton(android.R.string.cancel,
                            new DialogInterface.OnClickListener() {
                                @Override
                                public void onClick(DialogInterface dialog, int which) {
                                    result.cancel();
                                }
                            })
                    .setCancelable(false)
                    .create()
                    .show();
            return true;
        }
    });
    }
}