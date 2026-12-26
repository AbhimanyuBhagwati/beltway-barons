#!/usr/bin/env python3
"""Serves the game to this Mac only (127.0.0.1) and opens it in the browser. Close the window or press Ctrl-C to stop."""
import functools,http.server,os,sys,webbrowser
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,".js":"text/javascript",".glb":"model/gltf-binary"}
    def end_headers(s): s.send_header("Cache-Control","no-cache"); super().end_headers()
    def log_message(s,*a): pass
for port in range(8830,8850):
    try: srv=http.server.ThreadingHTTPServer(("127.0.0.1",port),functools.partial(H,directory=root)); break
    except OSError: continue
url=f"http://127.0.0.1:{port}/"; print("Beltway Barons is running at",url,flush=True)
if "--no-open" not in sys.argv: webbrowser.open(url)
try: srv.serve_forever()
except KeyboardInterrupt: pass
