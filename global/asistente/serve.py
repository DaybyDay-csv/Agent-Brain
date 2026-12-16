"""Private HTTP bridge for n8n. Bind to loopback; never expose publicly."""
import hmac, json, os, pathlib, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT=pathlib.Path(__file__).resolve().parents[2]
TOKEN=os.environ["BRAIN_BRIDGE_TOKEN"]
if len(TOKEN)<32: raise SystemExit("Bridge token must be at least 32 characters")
CONFIG=os.environ["BRAIN_CONFIG"]
STATE=os.environ["BRAIN_STATE"]
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data):
        body=json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
        if not hmac.compare_digest(self.headers.get("Authorization",""),"Bearer "+TOKEN):
            return self.reply(401,{"error":"unauthorized"})
        if self.path not in ["/review/morning","/review/midday","/review/evening"]:
            return self.reply(404,{"error":"unknown route"})
        phase=self.path.rsplit("/",1)[1]
        try:
            sync=subprocess.run(["bash",str(ROOT/"bin/brain-sync.sh"),"pull"],cwd=ROOT,timeout=60,capture_output=True)
            if sync.returncode: return self.reply(503,{"error":"sync failed"})
            result=subprocess.run([sys.executable,str(ROOT/"global/asistente/runtime.py"),phase,"--config",CONFIG,"--state",STATE],cwd=ROOT,timeout=180,capture_output=True,text=True)
            if result.returncode: return self.reply(409,{"error":"run failed or already reserved; inspect private state"})
            self.reply(200,json.loads(result.stdout))
        except (subprocess.TimeoutExpired,ValueError,OSError):
            self.reply(503,{"error":"runtime unavailable; inspect private state"})
    def log_message(self,*args): pass
if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",int(os.environ.get("BRAIN_BRIDGE_PORT","8765"))),Handler).serve_forever()
