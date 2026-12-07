package de.backbeat.tv

import android.content.Context
import fi.iki.elonen.NanoHTTPD
import fi.iki.elonen.NanoHTTPD.IHTTPSession
import fi.iki.elonen.NanoHTTPD.Response
import org.json.JSONArray
import org.json.JSONObject
import java.net.Inet4Address
import java.net.NetworkInterface
import java.util.concurrent.TimeUnit
import java.util.concurrent.locks.ReentrantLock

/**
 * Kleiner Webserver im Fernseher:
 *  - liefert die Backbeat-Seite aus den App-Dateien (offline),
 *  - vermittelt Nachrichten zwischen Fernseher und Handy im WLAN (Long-Polling).
 * Endpunkte: /  /ip  /code  /poll?t=..&since=..  /send?t=.. (POST)
 */
class LocalServer(private val ctx: Context, port: Int, private val code: String) : NanoHTTPD(port) {

    private class Room {
        val lock = ReentrantLock()
        val cond = lock.newCondition()
        var seq = 0L
        val msgs = ArrayList<Pair<Long, String>>()
    }

    private val rooms = HashMap<String, Room>()

    private fun room(t: String): Room = synchronized(rooms) { rooms.getOrPut(t) { Room() } }

    override fun serve(session: IHTTPSession): Response {
        return try {
            val uri = session.uri ?: "/"
            when {
                uri == "/ip" -> text(lanIp())
                uri == "/code" -> text(code)
                uri == "/poll" -> poll(session)
                uri == "/send" -> send(session)
                else -> asset(if (uri == "/" || uri.isEmpty()) "index.html" else uri.trimStart('/'))
            }
        } catch (e: Exception) {
            newFixedLengthResponse(Response.Status.INTERNAL_ERROR, "text/plain", e.toString())
        }
    }

    private fun text(s: String): Response {
        val r = newFixedLengthResponse(Response.Status.OK, "text/plain", s)
        r.addHeader("Cache-Control", "no-store")
        return r
    }

    private fun json(seq: Long, m: List<String>): Response {
        val o = JSONObject().put("seq", seq).put("m", JSONArray(m))
        val r = newFixedLengthResponse(Response.Status.OK, "application/json", o.toString())
        r.addHeader("Cache-Control", "no-store")
        return r
    }

    private fun poll(s: IHTTPSession): Response {
        val t = s.parms["t"] ?: "x"
        val since = s.parms["since"]?.toLongOrNull() ?: -1L
        val r = room(t)
        r.lock.lock()
        val result: Response = try {
            if (since < 0) {
                json(r.seq, emptyList())
            } else {
                var left = TimeUnit.SECONDS.toNanos(20)
                while (r.seq <= since && left > 0) left = r.cond.awaitNanos(left)
                json(r.seq, r.msgs.filter { it.first > since }.map { it.second })
            }
        } finally {
            r.lock.unlock()
        }
        return result
    }

    private fun send(s: IHTTPSession): Response {
        val t = s.parms["t"] ?: "x"
        val files = HashMap<String, String>()
        s.parseBody(files)
        val body = files["postData"] ?: ""
        val r = room(t)
        r.lock.lock()
        try {
            r.seq++
            r.msgs.add(Pair(r.seq, body))
            while (r.msgs.size > 200) r.msgs.removeAt(0)
            r.cond.signalAll()
        } finally {
            r.lock.unlock()
        }
        return text("ok")
    }

    private fun asset(path: String): Response {
        return try {
            val stream = ctx.assets.open(path)
            val mime = when (path.substringAfterLast('.', "").lowercase()) {
                "html" -> "text/html; charset=utf-8"
                "js" -> "text/javascript"
                "png" -> "image/png"
                "webmanifest", "json" -> "application/manifest+json"
                else -> "application/octet-stream"
            }
            val r = newChunkedResponse(Response.Status.OK, mime, stream)
            r.addHeader("Cache-Control", "no-store")
            r
        } catch (e: java.io.IOException) {
            newFixedLengthResponse(Response.Status.NOT_FOUND, "text/plain", "404")
        }
    }

    private fun lanIp(): String {
        try {
            val ifs = NetworkInterface.getNetworkInterfaces()
            while (ifs != null && ifs.hasMoreElements()) {
                val ni = ifs.nextElement()
                if (!ni.isUp || ni.isLoopback) continue
                val addrs = ni.inetAddresses
                while (addrs.hasMoreElements()) {
                    val a = addrs.nextElement()
                    if (a is Inet4Address && !a.isLoopbackAddress && a.isSiteLocalAddress) {
                        return a.hostAddress ?: ""
                    }
                }
            }
        } catch (e: Exception) {
        }
        return "127.0.0.1"
    }
}
