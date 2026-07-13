#!/usr/bin/env python3
"""Demo control panel — written for a NON-TECHNICAL viewer.

Each button tells a story in plain English, runs the real pipeline,
and shows what actually happened. Airtable and Slack are real.
"""
import json, os, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
for line in open(os.path.join(HERE, ".env")):
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.strip().split("=", 1); os.environ.setdefault(k, v)

PAT = os.environ["AIRTABLE_PAT"]; BASE = os.environ["AIRTABLE_BASE_ID"]; TBL = os.environ["AIRTABLE_TABLE_ID"]
AIR = f"https://api.airtable.com/v0/{BASE}/{TBL}"

def run(step):
    r = subprocess.run([sys.executable, os.path.join(HERE, "demo_step.py"), step],
                       capture_output=True, text=True, env=os.environ, timeout=60)
    return (r.stdout + r.stderr).strip()

def wipe():
    r = subprocess.run([sys.executable, os.path.join(HERE, "wipe_airtable.py")],
                       capture_output=True, text=True, env=os.environ, timeout=60)
    return (r.stdout + r.stderr).strip()

def table():
    req = urllib.request.Request(AIR, headers={"Authorization": f"Bearer {PAT}"})
    with urllib.request.urlopen(req) as x:
        recs = json.loads(x.read())["records"]
    return [r.get("fields", {}) for r in recs]

PAGE = """<!doctype html><meta charset=utf-8>
<title>Lead Capture — live demo</title>
<style>
 *{box-sizing:border-box} body{margin:0;font:16px/1.6 -apple-system,Segoe UI,Roboto,sans-serif;
   background:#f7f8fa;color:#1a2028}
 .wrap{max-width:900px;margin:0 auto;padding:28px 22px 60px}
 h1{font-size:1.6rem;margin:0 0 6px} .sub{color:#5b6572;margin:0 0 26px}
 .step{background:#fff;border:1px solid #e4e6e9;border-radius:12px;padding:18px 20px;margin-bottom:16px}
 .step h2{font-size:1.05rem;margin:0 0 4px}
 .step p{margin:0 0 14px;color:#5b6572;font-size:.95rem}
 button{background:#0b6e6e;color:#fff;border:0;border-radius:8px;padding:11px 20px;
   font:600 .95rem inherit;cursor:pointer}
 button:hover{opacity:.9} button:disabled{opacity:.45;cursor:default}
 button.ghost{background:#fff;color:#5b6572;border:1px solid #e4e6e9}
 .out{margin-top:13px;background:#0f1720;color:#d6e2ea;border-radius:8px;padding:13px 15px;
   font:13px/1.6 ui-monospace,Menlo,Consolas,monospace;white-space:pre-wrap;display:none}
 .out.on{display:block}
 table{width:100%;border-collapse:collapse;margin-top:10px;font-size:.9rem;background:#fff}
 th,td{border:1px solid #e4e6e9;padding:8px 11px;text-align:left}
 th{background:#f2f3f4;font-weight:600} .tag{padding:2px 9px;border-radius:999px;font-size:.78rem;font-weight:700}
 .hot{background:#fde8e8;color:#a02020} .cold{background:#e6f0fb;color:#1f5ea8}
 .warm{background:#fdf3d8;color:#8a6100} .rev{background:#eceef0;color:#5b6572}
 .note{color:#5b6572;font-size:.86rem;margin-top:8px}
</style>
<div class=wrap>
<h1>Lead capture &rarr; enrichment &rarr; scoring &rarr; Airtable &rarr; Slack</h1>
<p class=sub>A live walk-through. <b>Airtable and Slack are real</b> &mdash; watch them change as you click.
The enrichment provider is simulated so we can show you what happens when it fails, without touching your Apollo account.</p>

<div class=step>
  <h2>Step 1 &nbsp;&middot;&nbsp; A good lead fills in your form</h2>
  <p>Jo Chen from Acme Robotics submits the form. The workflow looks the company up, scores it against your rules, saves it, and tells your team.</p>
  <button onclick="go('1',this)">Submit a new lead</button>
  <div class=out id=o1></div>
</div>

<div class=step>
  <h2>Step 2 &nbsp;&middot;&nbsp; The same person submits <i>again</i></h2>
  <p>He double-clicked, or your form retried. Most workflows would now create a <b>second</b> record &mdash; and your sales team would call him twice.</p>
  <button onclick="go('2',this)">Submit the same lead again</button>
  <div class=out id=o2></div>
</div>

<div class=step>
  <h2>Step 3 &nbsp;&middot;&nbsp; The enrichment service goes down</h2>
  <p>Apollo is rate-limited or offline. In most workflows the lead is simply <b>lost</b>. Watch what happens here instead.</p>
  <button onclick="go('3',this)">Break Apollo, then submit a lead</button>
  <div class=out id=o3></div>
</div>

<div class=step>
  <h2>What landed in Airtable</h2>
  <p>Refresh your Airtable tab too &mdash; these are the same rows.</p>
  <button class=ghost onclick="load()">Refresh</button>
  <button class=ghost onclick="reset(this)">Clear table (start over)</button>
  <div id=tbl></div>
  <p class=note id=note></p>
</div>
</div>
<script>
async function go(step, btn){
  const out = document.getElementById('o'+step);
  btn.disabled = true; out.className='out on'; out.textContent='running…';
  const r = await fetch('/run/'+step, {method:'POST'});
  out.textContent = await r.text();
  btn.disabled = false; load();
}
async function reset(btn){
  btn.disabled=true; await fetch('/wipe',{method:'POST'}); btn.disabled=false;
  ['o1','o2','o3'].forEach(i=>{const e=document.getElementById(i); e.className='out'; e.textContent='';});
  load();
}
async function load(){
  const rows = await (await fetch('/table')).json();
  const cls = t => t==='hot'?'hot':t==='cold'?'cold':t==='warm'?'warm':'rev';
  document.getElementById('tbl').innerHTML = rows.length ? (
    '<table><tr><th>Name</th><th>Email</th><th>Company</th><th>Employees</th><th>Score</th><th>Tier</th><th>Why</th></tr>' +
    rows.map(f=>`<tr><td>${f.Name||''}</td><td>${f.email||''}</td><td>${f.company_name||'—'}</td>
      <td>${f.employees??'—'}</td><td>${f.score??'—'}</td>
      <td><span class="tag ${cls(f.tier)}">${f.tier||''}</span></td>
      <td style="color:#5b6572;font-size:.85rem">${f.reason||''}</td></tr>`).join('') + '</table>'
  ) : '<p style="color:#5b6572">Table is empty.</p>';
  const dup = rows.filter(f=>f.email==='jo@acmerobotics.com').length;
  document.getElementById('note').textContent = dup===1
    ? 'Jo submitted twice — he appears once. The email is used as an idempotency key: we check before we write, not after.'
    : '';
}
load();
</script>
"""

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/":       return self._send(200, PAGE)
        if self.path == "/table":  return self._send(200, json.dumps(table()), "application/json")
        self._send(404, "not found")

    def do_POST(self):
        if self.path.startswith("/run/"):
            step = {"1": "good", "2": "dup", "3": "fault"}.get(self.path.rsplit("/", 1)[1])
            if not step: return self._send(400, "bad step")
            return self._send(200, run(step), "text/plain; charset=utf-8")
        if self.path == "/wipe":   return self._send(200, wipe(), "text/plain; charset=utf-8")
        self._send(404, "not found")

    def log_message(self, *a): pass

if __name__ == "__main__":
    print("Demo panel:  http://localhost:8877")
    ThreadingHTTPServer(("0.0.0.0", 8877), H).serve_forever()
