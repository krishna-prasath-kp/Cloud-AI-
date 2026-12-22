"""Ask Anything: a small chatbot server. Needs Python 3.8+ and no extra packages."""
import json, os, urllib.error, urllib.request
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
API = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
PORT = int(os.environ.get("PORT", "8000"))
PAGE = Path(__file__).with_name("index.html")


def ask_ai(messages):
    rules = ("You are Ask Anything, a friendly, accurate chatbot. Answer clearly and briefly, "
             "using Markdown when it helps. Say so if you are unsure. Today is %s." % date.today())
    body = {
        "systemInstruction": {"parts": [{"text": rules}]},
        "contents": [{"role": "model" if m["role"] == "assistant" else "user",
                      "parts": [{"text": str(m["content"])}]} for m in messages],
    }
    req = urllib.request.Request(
        "%s/models/%s:generateContent" % (API, MODEL), json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": KEY})
    with urllib.request.urlopen(req, timeout=120) as res:
        data = json.load(res)
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content, kind="application/json"):
        data = content if isinstance(content, bytes) else json.dumps(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        # Refuse requests that reach this server under another site's name.
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")

    def do_GET(self):
        if self.local() and self.path in ("/", "/index.html"):
            self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self.reply(404, {"error": "Not found"})

    def do_POST(self):
        if not (self.local() and self.path == "/chat"
                and self.headers.get("Content-Type", "").startswith("application/json")):
            return self.reply(404, {"error": "Not found"})
        if not KEY:
            return self.reply(500, {"error": "No API key. Set GEMINI_API_KEY and restart the server."})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if size > 500_000:
                return self.reply(413, {"error": "Message too long."})
            self.reply(200, {"text": ask_ai(json.loads(self.rfile.read(size))["messages"])})
        except urllib.error.HTTPError as e:
            print("API error:", e.code, e.read().decode(errors="replace")[:500])
            msg = "Free limit reached. Try again later." if e.code == 429 else \
                  "The AI service returned error %s. See the terminal for details." % e.code
            self.reply(502, {"error": msg})
        except Exception as e:
            print("Error:", repr(e))
            self.reply(502, {"error": "Could not get an answer. See the terminal for details."})


if __name__ == "__main__":
    if not KEY:
        print("Warning: GEMINI_API_KEY is not set, so the bot cannot answer yet.")
    print("Open http://localhost:%d" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
