package de.backbeat.tv

import android.app.Activity
import android.app.UiModeManager
import android.content.Context
import android.content.res.Configuration
import android.graphics.Color
import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.view.Gravity
import android.view.WindowManager
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import fi.iki.elonen.NanoHTTPD

/**
 * Eine App für alle Geräte:
 *  - Fernseher / Fire TV: zeigt Backbeat im Vollbild, startet den lokalen Server und meldet sich im WLAN an.
 *  - Handy / Tablet: sucht den Fernseher im WLAN und öffnet die Fernbedienung.
 */
class MainActivity : Activity() {

    private var server: LocalServer? = null
    private var web: WebView? = null
    private var nsd: NsdManager? = null
    private var regListener: NsdManager.RegistrationListener? = null
    private var discListener: NsdManager.DiscoveryListener? = null
    private val ui = Handler(Looper.getMainLooper())
    private lateinit var code: String
    private var status: TextView? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        code = loadCode()
        nsd = getSystemService(Context.NSD_SERVICE) as NsdManager
        if (isTv()) startTv() else startRemote()
    }

    private fun isTv(): Boolean {
        val um = getSystemService(Context.UI_MODE_SERVICE) as UiModeManager
        return um.currentModeType == Configuration.UI_MODE_TYPE_TELEVISION ||
            packageManager.hasSystemFeature("amazon.hardware.fire_tv")
    }

    private fun loadCode(): String {
        val prefs = getSharedPreferences("bb", MODE_PRIVATE)
        var c = prefs.getString("code", null)
        if (c == null || c.length != 6) {
            val a = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
            c = (1..6).map { a[(Math.random() * a.length).toInt()] }.joinToString("")
            prefs.edit().putString("code", c).apply()
        }
        return c
    }

    // ---------- Fernseher ----------

    private fun startTv() {
        try {
            server = LocalServer(this, PORT, code).also { it.start(NanoHTTPD.SOCKET_READ_TIMEOUT, false) }
        } catch (e: Exception) {
            // Port belegt: App läuft wahrscheinlich schon
        }
        try {
            val info = NsdServiceInfo().apply {
                serviceName = "Backbeat"
                serviceType = SERVICE_TYPE
                port = PORT
                setAttribute("c", code)
            }
            regListener = object : NsdManager.RegistrationListener {
                override fun onServiceRegistered(i: NsdServiceInfo?) {}
                override fun onRegistrationFailed(i: NsdServiceInfo?, e: Int) {}
                override fun onServiceUnregistered(i: NsdServiceInfo?) {}
                override fun onUnregistrationFailed(i: NsdServiceInfo?, e: Int) {}
            }
            nsd?.registerService(info, NsdManager.PROTOCOL_DNS_SD, regListener)
        } catch (e: Exception) {
        }
        showWeb("http://127.0.0.1:$PORT/?m=tv&k=$code")
    }

    // ---------- Handy / Tablet ----------

    private fun startRemote() {
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(48, 120, 48, 48)
            setBackgroundColor(0xFF0E111A.toInt())
        }
        val st = TextView(this).apply {
            text = "Fernseher wird gesucht …"
            setTextColor(Color.WHITE)
            textSize = 20f
            gravity = Gravity.CENTER
        }
        status = st
        val again = Button(this).apply {
            text = "Erneut suchen"
            setOnClickListener { stopDiscovery(); startDiscovery() }
        }
        val ip = EditText(this).apply {
            hint = "IP-Adresse des Fernsehers"
            setTextColor(Color.WHITE)
            setHintTextColor(Color.GRAY)
            inputType = InputType.TYPE_CLASS_TEXT
        }
        val manual = Button(this).apply {
            text = "Mit IP verbinden"
            setOnClickListener {
                val a = ip.text.toString().trim()
                if (a.isNotEmpty()) {
                    stopDiscovery()
                    showWeb("http://" + a + ":" + PORT + "/?m=rc")
                }
            }
        }
        box.addView(st)
        box.addView(again)
        box.addView(ip)
        box.addView(manual)
        setContentView(box)
        startDiscovery()
    }

    private fun startDiscovery() {
        status?.text = "Fernseher wird gesucht …"
        val l = object : NsdManager.DiscoveryListener {
            override fun onStartDiscoveryFailed(t: String?, e: Int) {}
            override fun onStopDiscoveryFailed(t: String?, e: Int) {}
            override fun onDiscoveryStarted(t: String?) {}
            override fun onDiscoveryStopped(t: String?) {}
            override fun onServiceLost(i: NsdServiceInfo?) {}
            override fun onServiceFound(i: NsdServiceInfo?) {
                if (i == null || !i.serviceType.contains("_backbeat")) return
                try {
                    nsd?.resolveService(i, object : NsdManager.ResolveListener {
                        override fun onResolveFailed(r: NsdServiceInfo?, e: Int) {}
                        override fun onServiceResolved(r: NsdServiceInfo?) {
                            val host = r?.host?.hostAddress ?: return
                            val c = r.attributes["c"]?.let { String(it) } ?: ""
                            runOnUiThread {
                                stopDiscovery()
                                showWeb("http://" + host + ":" + r.port + "/?m=rc&c=" + c)
                            }
                        }
                    })
                } catch (e: Exception) {
                }
            }
        }
        discListener = l
        try {
            nsd?.discoverServices(SERVICE_TYPE, NsdManager.PROTOCOL_DNS_SD, l)
        } catch (e: Exception) {
        }
        ui.postDelayed({
            if (web == null) status?.text = "Kein Fernseher gefunden. Beide Geräte im selben WLAN?"
        }, 10000)
    }

    private fun stopDiscovery() {
        try {
            discListener?.let { nsd?.stopServiceDiscovery(it) }
        } catch (e: Exception) {
        }
        discListener = null
    }

    // ---------- Gemeinsam ----------

    private fun showWeb(url: String) {
        val w = WebView(this)
        web = w
        setContentView(w)
        w.setBackgroundColor(0xFF0E111A.toInt())
        w.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            mediaPlaybackRequiresUserGesture = false
            cacheMode = WebSettings.LOAD_NO_CACHE
        }
        w.webViewClient = WebViewClient()
        w.requestFocus()
        w.loadUrl(url)
    }

    // Zurück: erst in der App zurück, am Ende die App beenden
    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        val w = web
        if (w == null) {
            finish()
            return
        }
        w.evaluateJavascript(
            "(function(){var b=document.getElementById('back');" +
                "if(b&&b.offsetParent){b.click();return 1}return 0})()"
        ) { r -> if (r != "1") finish() }
    }

    override fun onDestroy() {
        stopDiscovery()
        try {
            regListener?.let { nsd?.unregisterService(it) }
        } catch (e: Exception) {
        }
        server?.stop()
        super.onDestroy()
    }

    companion object {
        const val PORT = 8080
        const val SERVICE_TYPE = "_backbeat._tcp."
    }
}
