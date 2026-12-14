package io.github.ccch1mneyyy.dsh_app.chatgpt

import android.content.Context
import android.graphics.Color
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.view.View
import android.webkit.CookieManager
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.SslErrorHandler
import android.net.http.SslError
import androidx.webkit.ProfileStore
import androidx.webkit.WebMessageCompat
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import io.flutter.embedding.engine.plugins.FlutterPlugin
import io.flutter.plugin.common.BinaryMessenger
import io.flutter.plugin.common.EventChannel
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel
import io.flutter.plugin.common.StandardMessageCodec
import io.flutter.plugin.platform.PlatformView
import io.flutter.plugin.platform.PlatformViewFactory

class ChatGptGuestWebViewPlugin : FlutterPlugin {
    override fun onAttachedToEngine(binding: FlutterPlugin.FlutterPluginBinding) {
        binding.platformViewRegistry.registerViewFactory(
            VIEW_TYPE,
            GuestWebViewFactory(binding.binaryMessenger, binding.applicationContext),
        )
    }

    override fun onDetachedFromEngine(binding: FlutterPlugin.FlutterPluginBinding) = Unit

    companion object {
        const val VIEW_TYPE = "dsh.chatgpt.guest_webview"
    }
}

private class GuestWebViewFactory(
    private val messenger: BinaryMessenger,
    private val applicationContext: Context,
) : PlatformViewFactory(StandardMessageCodec.INSTANCE) {
    override fun create(context: Context, viewId: Int, args: Any?): PlatformView {
        return GuestWebViewPlatformView(context, viewId, messenger)
    }
}

private class GuestWebViewPlatformView(
    context: Context,
    viewId: Int,
    messenger: BinaryMessenger,
) : PlatformView, MethodChannel.MethodCallHandler, EventChannel.StreamHandler {
    private val profileName = "dsh-chatgpt-guest"
    private val mainHandler = Handler(Looper.getMainLooper())
    private var eventSink: EventChannel.EventSink? = null
    private val profileSupported = WebViewFeature.isFeatureSupported(WebViewFeature.MULTI_PROFILE)
    private val messageListenerSupported = WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)
    private val ready = profileSupported && messageListenerSupported
    private val methods = MethodChannel(messenger, "dsh.chatgpt.guest/methods/$viewId")
    private val events = EventChannel(messenger, "dsh.chatgpt.guest/events/$viewId")
    private val webView: WebView = WebView(context)

    init {
        // Set the isolated profile immediately after construction, before settings,
        // navigation, cookies, or storage can be touched.
        if (profileSupported) {
            WebViewCompat.setProfile(webView, profileName)
        }

        webView.setBackgroundColor(Color.WHITE)
        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            databaseEnabled = true
            allowFileAccess = false
            allowContentAccess = false
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
            javaScriptCanOpenWindowsAutomatically = false
            setSupportMultipleWindows(false)
            mediaPlaybackRequiresUserGesture = true
            safeBrowsingEnabled = true
        }

        if (ready) {
            WebViewCompat.addWebMessageListener(
                webView,
                "DshAnon",
                setOf("https://chatgpt.com", "https://*.chatgpt.com"),
            ) { view, message, sourceOrigin, isMainFrame, _ ->
                if (!isMainFrame || !isAllowedHost(sourceOrigin)) return@addWebMessageListener
                val data = message.data ?: return@addWebMessageListener
                emit(mapOf("type" to "bridgeMessage", "data" to data))
            }
        }

        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(
                view: WebView,
                request: WebResourceRequest,
            ): Boolean {
                return request.isForMainFrame && !isAllowedUrl(request.url)
            }

            override fun onPageStarted(view: WebView, url: String, favicon: android.graphics.Bitmap?) {
                emit(mapOf("type" to "pageStarted", "url" to safePageUrl(url)))
            }

            override fun onPageFinished(view: WebView, url: String) {
                emit(mapOf("type" to "pageFinished", "url" to safePageUrl(url), "title" to (view.title ?: "")))
            }

            override fun onReceivedError(
                view: WebView,
                request: WebResourceRequest,
                error: WebResourceError,
            ) {
                if (request.isForMainFrame) {
                    emit(mapOf("type" to "pageError", "code" to error.errorCode, "description" to error.description.toString()))
                }
            }

            override fun onReceivedHttpError(
                view: WebView,
                request: WebResourceRequest,
                errorResponse: WebResourceResponse,
            ) {
                if (request.isForMainFrame) {
                    emit(mapOf("type" to "httpError", "status" to errorResponse.statusCode))
                }
            }

            override fun onReceivedSslError(view: WebView, handler: SslErrorHandler, error: SslError) {
                handler.cancel()
                emit(mapOf("type" to "sslError", "primaryError" to error.primaryError))
            }

            override fun onRenderProcessGone(view: WebView, detail: android.webkit.RenderProcessGoneDetail): Boolean {
                emit(mapOf("type" to "rendererGone", "didCrash" to detail.didCrash()))
                return true
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onPermissionRequest(request: android.webkit.PermissionRequest) {
                request.deny()
            }
        }

        methods.setMethodCallHandler(this)
        events.setStreamHandler(this)
    }

    override fun getView(): View = webView

    override fun onListen(arguments: Any?, sink: EventChannel.EventSink) {
        eventSink = sink
        emit(
            mapOf(
                "type" to "capabilities",
                "profileSupported" to profileSupported,
                "messageListenerSupported" to messageListenerSupported,
                "ready" to ready,
            ),
        )
    }

    override fun onCancel(arguments: Any?) {
        eventSink = null
    }

    override fun onMethodCall(call: MethodCall, result: MethodChannel.Result) {
        if (!ready) {
            result.error("guest_webview_unavailable", "This Android System WebView does not support isolated profiles and secure web-message listeners.", null)
            return
        }
        when (call.method) {
            "loadGuest" -> {
                val url = call.argument<String>("url") ?: "https://chatgpt.com/"
                val parsed = runCatching { Uri.parse(url) }.getOrNull()
                if (parsed == null || !isAllowedUrl(parsed)) {
                    result.error("blocked_url", "Only the ChatGPT guest website can be loaded.", null)
                    return
                }
                webView.loadUrl(parsed.toString())
                result.success(null)
            }
            "evaluate" -> {
                val script = call.argument<String>("script")
                if (script.isNullOrEmpty() || script.length > 100_000) {
                    result.error("bad_script", "A non-empty script of at most 100 KB is required.", null)
                    return
                }
                if (!isAllowedUrl(runCatching { Uri.parse(webView.url ?: "") }.getOrNull())) {
                    result.error("page_not_ready", "The ChatGPT guest page is not loaded.", null)
                    return
                }
                webView.evaluateJavascript(script) { value -> result.success(value) }
            }
            "currentUrl" -> result.success(safePageUrl(webView.url ?: ""))
            "canGoBack" -> result.success(webView.canGoBack())
            "goBack" -> {
                if (webView.canGoBack()) webView.goBack()
                result.success(null)
            }
            "reload" -> {
                webView.reload()
                result.success(null)
            }
            "clearGuestData" -> {
                clearGuestData(result)
            }
            else -> result.notImplemented()
        }
    }

    private fun clearGuestData(result: MethodChannel.Result) {
        webView.stopLoading()
        webView.clearHistory()
        webView.clearCache(true)
        val profile = runCatching { ProfileStore.getInstance().getProfile(profileName) }.getOrNull()
        if (profile == null) {
            result.success(false)
            return
        }
        profile.cookieManager.removeAllCookies {
            profile.webStorage.deleteAllData()
            result.success(true)
        }
    }

    private fun emit(event: Map<String, Any?>) {
        val deliver: () -> Unit = { eventSink?.success(event) }
        if (Looper.myLooper() == Looper.getMainLooper()) deliver() else mainHandler.post(deliver)
    }

    private fun isAllowedHost(uri: Uri): Boolean {
        val host = uri.host?.lowercase() ?: return false
        return host == "chatgpt.com" || host.endsWith(".chatgpt.com")
    }

    private fun isAllowedUrl(uri: Uri?): Boolean {
        if (uri == null || uri.scheme != "https") return false
        return isAllowedHost(uri)
    }

    private fun safePageUrl(url: String): String {
        val parsed = runCatching { Uri.parse(url) }.getOrNull() ?: return ""
        if (!isAllowedUrl(parsed)) return ""
        return parsed.buildUpon().clearQuery().fragment(null).build().toString()
    }

    override fun dispose() {
        methods.setMethodCallHandler(null)
        events.setStreamHandler(null)
        eventSink = null
        webView.stopLoading()
        webView.removeAllViews()
        webView.destroy()
    }
}
