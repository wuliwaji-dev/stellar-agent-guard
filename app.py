"""Agent Guard web dashboard (stdlib only).

Owner sets policy in the browser; an agent (or the owner simulating one)
proposes payments; the guard approves/blocks with reasons and shows the
hash-chained audit log. Approved payments can optionally settle on
Stellar testnet if AGENT_SECRET is set in the environment (testnet only).
Run: python3 app.py  -> http://localhost:8765
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from guard import AgentGuard, Policy

guard = AgentGuard(Policy(per_tx_limit=5, daily_limit=12,
                          allowlist=set(), approval_threshold=3))

PAGE = """<!doctype html><meta charset=utf-8><title>Agent Guard — Stellar</title>
<style>body{font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px}
input{padding:8px;margin:4px}button{padding:8px 16px;cursor:pointer}
.ok{color:green}.bad{color:#c00}pre{background:#f4f4f4;padding:12px;overflow:auto}</style>
<h1>🛡 Agent Guard for Stellar</h1>
<p>AI agents can hold wallets and pay for APIs — owners need guardrails
before an agent spends unsupervised. Set policy, propose a payment,
the guard decides. Only approved payments reach Stellar.</p>
<h3>Policy</h3>
Per-tx limit <input id=ptx type=number value=5 step=any> XLM
Daily limit <input id=daily type=number value=12 step=any> XLM
Human-approval above <input id=thr type=number value=3 step=any> XLM<br>
Allowlist (comma-separated G... addresses, empty = any)
<input id=allow size=60 placeholder="GDYALJUJ..."><br>
<button onclick="setPolicy()">Save policy</button> <span id=pmsg></span>
<h3>Agent proposes payment</h3>
Destination <input id=dest size=56 placeholder="G...">
Amount <input id=amt type=number step=any value=1.5> XLM
<button onclick="propose()">Propose</button>
<p id=result></p>
<h3>Audit log (hash-chained)</h3><pre id=audit>—</pre>
<script>
async function post(u,b){const r=await fetch(u,{method:'POST',
 headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});return r.json()}
async function setPolicy(){const d=await post('/policy',{per_tx:+ptx.value,
 daily:+daily.value,threshold:+thr.value,
 allowlist:allow.value.split(',').map(s=>s.trim()).filter(Boolean)});
 pmsg.textContent='saved ✓';refresh()}
async function propose(){const d=await post('/propose',
 {destination:dest.value.trim(),amount:+amt.value});
 result.innerHTML=d.approved?'<b class=ok>APPROVED</b> — '+d.reason
  +(d.tx_hash?'<br>tx: <a target=_blank href="https://stellar.expert/explorer/testnet/tx/'
   +d.tx_hash+'">'+d.tx_hash+'</a>':'<br>(dry-run: set AGENT_SECRET to settle on testnet)')
  :'<b class=bad>BLOCKED</b> — '+d.reason
  +(d.needs_human_approval?' (human approval required)':'');refresh()}
async function refresh(){const d=await (await fetch('/audit')).json();
 audit.textContent=JSON.stringify(d,null,1)}
refresh()
</script>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, ctype="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/audit":
            self._send(json.dumps({"valid": guard.verify_audit_chain(),
                                   "entries": guard.audit_log()}).encode())
        else:
            self._send(PAGE.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/policy":
            guard.policy = Policy(per_tx_limit=float(data["per_tx"]),
                                  daily_limit=float(data["daily"]),
                                  allowlist=set(data.get("allowlist", [])),
                                  approval_threshold=float(data["threshold"]))
            self._send(b'{"ok":true}')
        elif self.path == "/propose":
            d = guard.check(data["destination"], float(data["amount"]))
            out = {"approved": d.approved, "reason": d.reason,
                   "needs_human_approval": d.needs_human_approval, "tx_hash": None}
            secret = os.environ.get("AGENT_SECRET")
            if d.approved and secret:
                from stellar_sdk import Keypair
                from stellar_pay import submit_payment
                resp = submit_payment(Keypair.from_secret(secret),
                                      data["destination"], float(data["amount"]),
                                      guard.audit_log()[-1]["hash"])
                out["tx_hash"] = resp["hash"]
            self._send(json.dumps(out).encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"Agent Guard at http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
