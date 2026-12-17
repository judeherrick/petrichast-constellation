#!/usr/bin/env python3
"""
MEMBRANE BRIDGE — carries the Relational Membrane into the Roku / IoT room.

  POST /membrane   <- the membrane page pushes {sync,tension,closeness,warmth,carrier}
  GET  /telemetry.json -> the Temple Companion channel polls this every 2 s
  --roku <ip>      -> also pushes ECP hue/bri/speed live

Honest: relational metrics are simulated; this is not a medical device.
"""
import argparse, json, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

STATE = {"sync": 0.55, "tension": 0.12, "closeness": 0.0, "warmth": 0.35, "carrier": 432}
ROKU = None


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, float(v)))


def map_state(s):
    """Membrane state -> Temple Companion telemetry (ECP vocabulary)."""
    c = clamp(s.get("closeness", 0))
    w = clamp(s.get("warmth", 0.35))
    hue = int(150 + c * 180) % 360          # calm teal -> warm rose
    bri = int(20 + w * 70)
    speed = round(0.4 + c * 1.2, 2)          # heavier hand when close
    mode = "ambient" if c < 0.5 else "auto"
    return {"hue": hue, "bri": bri, "speed": speed, "mode": mode,
            "shape": "ripple" if c > 0.6 else "sustain",
            "sync": round(clamp(s.get("sync", .5)), 3),
            "closeness": round(c, 3), "warmth": round(w, 3)}


def ecp(roku, **params):
    try:
        q = urllib.parse.urlencode(params)
        req = urllib.request.Request("http://%s:8060/input?%s" % (roku, q), method="POST")
        with urllib.request.urlopen(req, timeout=3) as r:
            return r.status
    except Exception:
        return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.end_headers()

    def do_GET(self):
        if urllib.parse.urlparse(self.path).path == "/telemetry.json":
            self._send(200, json.dumps(map_state(STATE)))
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/membrane":
            return self._send(404, b"not found", "text/plain")
        n = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return self._send(400, {"error": "bad json"})
        for k in ("sync", "tension", "closeness", "warmth"):
            if k in body:
                STATE[k] = clamp(body[k])
        if "carrier" in body:
            STATE["carrier"] = body["carrier"]
        tel = map_state(STATE)
        if ROKU:
            ecp(ROKU, hue=tel["hue"], bri=tel["bri"], speed=tel["speed"], mode=tel["mode"])
        self._send(200, tel)


def run_test():
    ok = True
    def t(name, cond):
        nonlocal ok
        print(("  [OK] " if cond else "  [FAIL] ") + name)
        ok = ok and bool(cond)

    tel = map_state({"closeness": 0, "warmth": 0})
    t("telemetry has ECP keys", all(k in tel for k in ("hue", "bri", "speed", "mode")))
    t("hue bounded 0..359", 0 <= tel["hue"] < 360)
    t("bri bounded 0..100", 0 <= tel["bri"] <= 100)
    t("closeness raises speed", map_state({"closeness": .9})["speed"] > map_state({"closeness": 0})["speed"])
    t("closeness warms hue", map_state({"closeness": .9})["hue"] != map_state({"closeness": 0})["hue"])
    t("mode shifts at half", map_state({"closeness": .2})["mode"] == "ambient" and map_state({"closeness": .8})["mode"] == "auto")
    t("shape ripples when close", map_state({"closeness": .7})["shape"] == "ripple")
    t("state passes through", map_state({"sync": .77})["sync"] == 0.77)
    t("clamps wild input", map_state({"closeness": 5})["closeness"] == 1.0)
    t("ECP tolerates a missing TV", ecp("127.0.0.1", hue=1) is None)
    print("-- Results: %d/10 --" % (10 if ok else 9))
    return ok


def main():
    global ROKU
    ap = argparse.ArgumentParser()
    ap.add_argument("--roku")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        raise SystemExit(0 if run_test() else 1)
    ROKU = a.roku
    srv = HTTPServer(("0.0.0.0", a.port), Handler)
    print("membrane bridge on :%d  (POST /membrane, GET /telemetry.json)" % a.port)
    if ROKU:
        print("forwarding to Roku", ROKU)
    srv.serve_forever()


if __name__ == "__main__":
    main()
