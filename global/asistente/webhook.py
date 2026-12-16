"""Loopback webhook receiver; deploy behind a TLS reverse proxy."""
import hmac, os, pathlib, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from feedback import ingest
STATE=pathlib.Path(os.environ["BRAIN_STATE"]).resolve()
if STATE.is_relative_to(pathlib.Path(__file__).resolve().parents[2]): raise SystemExit("Private state required")
STATE.mkdir(parents=True,exist_ok=True)
SECRET=os.environ["BRAIN_WA_APP_SECRET"]
VERIFY=os.environ["BRAIN_WA_VERIFY_TOKEN"]
SENDER=os.environ["BRAIN_WA_RECIPIENT"]
PHONE=os.environ["BRAIN_WA_PHONE_ID"]
if not all((SECRET,VERIFY,SENDER,PHONE)): raise SystemExit("Missing credentials")
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,body=b""):
        self.send_response(status)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        u=urlsplit(self.path)
        if u.path!="/whatsapp": return self.reply(404)
        q=parse_qs(u.query)
        if q.get("hub.mode")==["subscribe"] and hmac.compare_digest(q.get("hub.verify_token",[""])[0],VERIFY):
            return self.reply(200,q.get("hub.challenge",[""])[0].encode())
        self.reply(403)
    def do_POST(self):
        if self.path!="/whatsapp": return self.reply(404)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=1048576: return self.reply(413)
            self.connection.settimeout(10)
            raw=self.rfile.read(n)
            with sqlite3.connect(STATE/"runtime.sqlite") as db:
                ingest(db,raw,self.headers.get("X-Hub-Signature-256",""),SECRET,SENDER,PHONE)
            self.reply(200)
        except (ValueError,KeyError,TypeError): self.reply(400)
        except (OSError,sqlite3.Error): self.reply(503)
    def log_message(self,*args): pass
if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",8766),Handler).serve_forever()
