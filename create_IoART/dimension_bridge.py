#!/usr/bin/env python3
"""dimension_bridge.py — the Dimension Bridge (DTP 0.1, stdlib only).

  POST /api/dimension   {seed,name,width,maxiter,base_mm,relief_mm}
        -> DTP record + validation + artifact links (obj, stl)
  GET  /api/dimensions  -> every forged dimension (dtp.json)
  GET  /api/artifacts/<id>/<file>
  GET  /api/health

Run: python3 dimension_bridge.py [--port 8766] [--out dir]
"""
import argparse, hashlib, json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pocket_dimension_v2 as pd

ROOT = Path(__file__).resolve().parent.parent / "dimension_bridge_out"


def dim_id(seed, width, maxiter, base, relief):
    raw = f"{seed}|{width}|{maxiter}|{base}|{relief}"
    return hashlib.sha1(raw.encode()).hexdigest()[:10]


def make_dimension(seed, name=None, width=48, maxiter=96, base_mm=None, relief_mm=None, out=None):
    out = Path(out or ROOT)
    base_mm = pd.BASE_MM if base_mm is None else float(base_mm)
    relief_mm = pd.RELIEF_MM if relief_mm is None else float(relief_mm)
    width = max(8, min(96, int(width)))
    maxiter = max(16, min(256, int(maxiter)))
    did = dim_id(seed, width, maxiter, base_mm, relief_mm)
    d = out / did
    d.mkdir(parents=True, exist_ok=True)
    v = pd.Viewport()
    h = max(2, round(width * v.aspect))
    mesh = pd.build_solid(width, h, maxiter, v, width_mm=pd.WIDTH_MM,
                          height_mm=pd.HEIGHT_MM, base_mm=base_mm, relief_mm=relief_mm)
    val = pd.validate(mesh)
    (d / "pocket_dimension.obj").write_text(pd.to_obj(mesh))
    (d / "pocket_dimension.stl").write_text(pd.to_stl(mesh))
    (d / "validation.json").write_text(json.dumps(val, indent=1))
    rec = {
        "protocol": "DTP", "version": "0.1",
        "dimension": {
            "id": did, "name": (name or seed[:60]),
            "origin": {"engine": "ECHO", "seed": seed},
            "geometry": {"engine": "CHAMBER", "generator": "mandelbrot",
                         "parameters": {"iterations": maxiter, "grid": width,
                                        "width_mm": pd.WIDTH_MM, "height_mm": pd.HEIGHT_MM,
                                        "base_mm": base_mm, "relief_mm": relief_mm}},
            "fabrication": {"validation_required": True, "formats": ["obj", "stl"]},
            "artifacts": {
                "obj": f"/api/artifacts/{did}/pocket_dimension.obj",
                "stl": f"/api/artifacts/{did}/pocket_dimension.stl",
                "validation": f"/api/artifacts/{did}/validation.json",
            },
        },
        "validation": val,
    }
    (d / "dtp.json").write_text(json.dumps(rec, indent=1))
    return rec


def list_dimensions(out=None):
    out = Path(out or ROOT)
    if not out.exists():
        return []
    return [json.loads(p.read_text()) for p in sorted(out.glob("*/dtp.json"))]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/api/health":
            return self._json({"ok": True, "protocol": "DTP", "version": "0.1"})
        if p == "/api/dimensions":
            return self._json({"dimensions": list_dimensions()})
        if p.startswith("/api/artifacts/"):
            parts = p.split("/")
            if len(parts) == 5:
                f = ROOT / parts[3] / parts[4]
                if f.is_file() and f.resolve().parent == (ROOT / parts[3]).resolve():
                    self.send_response(200)
                    self.send_header("Content-Type", "application/octet-stream")
                    self._cors()
                    self.end_headers()
                    self.wfile.write(f.read_bytes())
                    return
            return self._json({"error": "not found"}, 404)
        self._json({"error": "unknown path"}, 404)

    def do_POST(self):
        if self.path.split("?")[0] != "/api/dimension":
            return self._json({"error": "unknown path"}, 404)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(n) or b"{}")
            seed = str(body.get("seed") or "").strip()
            if not seed:
                return self._json({"error": "seed is required"}, 400)
            rec = make_dimension(seed, body.get("name"), body.get("width", 48),
                                 body.get("maxiter", 96), body.get("base_mm"), body.get("relief_mm"))
            return self._json(rec)
        except Exception as e:
            return self._json({"error": str(e)}, 500)


def run_tests():
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory() as td:
        rec = make_dimension("a city where memories become architecture", "Memory City",
                             width=24, maxiter=48, out=td)
        v = rec["validation"]
        checks = [
            ("DTP envelope", rec.get("protocol") == "DTP" and rec["dimension"]["origin"]["seed"].startswith("a city")),
            ("seed recorded", rec["dimension"]["origin"]["engine"] == "ECHO"),
            ("geometry params", rec["dimension"]["geometry"]["engine"] == "CHAMBER"),
            ("mesh is valid", bool(v.get("valid"))),
            ("positive volume", v.get("volume_mm3", 0) > 0),
            ("no degenerate faces", v.get("degenerate", 1) == 0),
            ("deterministic id", rec["dimension"]["id"] == dim_id("a city where memories become architecture", 24, 48, pd.BASE_MM, pd.RELIEF_MM)),
            ("artifacts exist", all((Path(td) / rec["dimension"]["id"] / f).is_file() for f in ["pocket_dimension.obj", "pocket_dimension.stl", "validation.json", "dtp.json"])),
            ("listing finds it", len(list_dimensions(td)) == 1),
            ("obj non-empty", (Path(td) / rec["dimension"]["id"] / "pocket_dimension.obj").stat().st_size > 100),
        ]
        for name, passed in checks:
            print(("  [OK] " if passed else "  [FAIL] ") + name)
            ok = ok and passed
    print("-- Results:", "ALL PASS" if ok else "FAIL", "--")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--out", default=None)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        sys.exit(run_tests())
    if a.out:
        ROOT = Path(a.out)
    srv = ThreadingHTTPServer(("0.0.0.0", a.port), Handler)
    print(f"Dimension Bridge on http://localhost:{a.port}  (DTP 0.1)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
