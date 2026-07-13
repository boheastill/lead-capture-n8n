#!/usr/bin/env python3
"""Mock Apollo.io enrichment API — same endpoints & JSON shape as the real thing.
Lets the whole pipeline run end-to-end with zero credentials shared.
Real:  POST https://api.apollo.io/v1/organizations/enrich?domain=...
Mock:  POST http://localhost:8899/v1/organizations/enrich?domain=...
Also supports fault injection to prove the pipeline never loses a lead."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, urllib.parse

# Fault switch: flip via  GET /_fault/on  |  /_fault/off
STATE = {"fail": False}

# A small directory keyed by email domain — mirrors Apollo's organization payload
DIRECTORY = {
    "acmerobotics.com": {"name": "Acme Robotics", "estimated_num_employees": 850,
                         "industry": "industrial automation", "annual_revenue": 120_000_000,
                         "website_url": "https://acmerobotics.com", "country": "United States"},
    "brightdental.co.uk": {"name": "Bright Dental Group", "estimated_num_employees": 40,
                           "industry": "hospital & health care", "annual_revenue": 6_000_000,
                           "website_url": "https://brightdental.co.uk", "country": "United Kingdom"},
    "solotools.io": {"name": "Solo Tools", "estimated_num_employees": 3,
                     "industry": "computer software", "annual_revenue": 200_000,
                     "website_url": "https://solotools.io", "country": "United Kingdom"},
}

class H(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/_fault/on":
            STATE["fail"] = True;  return self._send(200, {"fault": "on"})
        if self.path == "/_fault/off":
            STATE["fail"] = False; return self._send(200, {"fault": "off"})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if not u.path.startswith("/v1/organizations/enrich"):
            return self._send(404, {"error": "not found"})
        # Fault injection: behave exactly like a rate-limited / down Apollo
        if STATE["fail"]:
            return self._send(429, {"error": "rate limit exceeded"})
        q = urllib.parse.parse_qs(u.query)
        domain = (q.get("domain") or [""])[0].lower()
        org = DIRECTORY.get(domain)
        if not org:   # unknown domain — Apollo returns null organization, not an error
            return self._send(200, {"organization": None})
        self._send(200, {"organization": org})

    def log_message(self, *a): pass

if __name__ == "__main__":
    print("Mock Apollo on :8899  (fault: /_fault/on | /_fault/off)")
    HTTPServer(("0.0.0.0", 8899), H).serve_forever()
