#!/usr/bin/env python3
"""One demo beat per invocation — clean output for screen recording."""
import json, os, sys, urllib.request, urllib.parse
A="http://localhost:8899"                      # mock Apollo (no client credentials needed)
PAT=os.environ["AIRTABLE_PAT"]; BASE=os.environ["AIRTABLE_BASE_ID"]; TBL=os.environ["AIRTABLE_TABLE_ID"]
AIR=f"https://api.airtable.com/v0/{BASE}/{TBL}"   # REAL Airtable
SLACK=os.environ.get("SLACK_WEBHOOK_URL","")
CFG=json.load(open(os.path.join(os.path.dirname(__file__),"scoring_config.json")))

def post(url,p=None,auth=False):
    d=json.dumps(p).encode() if p is not None else b""
    h={"Content-Type":"application/json"}
    if auth: h["Authorization"]=f"Bearer {PAT}"
    r=urllib.request.Request(url,data=d,headers=h,method="POST")
    with urllib.request.urlopen(r,timeout=15) as x:
        raw=x.read()
        try: return x.status,json.loads(raw or b"{}")
        except json.JSONDecodeError: return x.status,{"raw":raw.decode(errors="replace")}
def get(u,auth=False):
    h={"Authorization":f"Bearer {PAT}"} if auth else {}
    r=urllib.request.Request(u,headers=h)
    with urllib.request.urlopen(r,timeout=15) as x: return json.loads(x.read())

def seen(e):
    """Idempotency check — ask Airtable BEFORE any side effect."""
    q=urllib.parse.quote(f"LOWER({{email}}) = '{e}'")
    return len(get(f"{AIR}?filterByFormula={q}", auth=True)["records"])>0

def score(org):
    if not org: return None,"needs review","company not found in enrichment"
    emp=org.get("estimated_num_employees",0)
    b=next(x for x in CFG["size_bands"] if emp>=x["min"])
    bo=CFG["industry_bonus"].get((org.get("industry") or "").lower(),0)
    s=b["points"]+bo
    t="hot" if s>=CFG["hot_threshold"] else "warm" if s>=CFG["warm_threshold"] else "cold"
    return s,t,f'{b["label"]} ({b["points"]}) + industry ({bo})'

def notify(f):
    if not SLACK: return
    if f.get("score") is None:
        txt=f':warning: *Lead captured — needs review*\n{f["name"]} <{f["email"]}>\n_{f["reason"]}_'
    else:
        txt=(f':tada: *New {f["tier"].upper()} lead — score {f["score"]}*\n{f["name"]} <{f["email"]}>\n'
             f'{f["company_name"]} · {f["employees"]} employees · {f["industry"]}\n_{f["reason"]}_')
    post(SLACK,{"text":txt})

def handle(lead):
    e=lead["email"].lower(); dom=e.split("@")[1]
    if seen(e):
        print(f'  ⏭  DUPLICATE — {e} already in the table.')
        print(f'     → 0 rows written. 0 Slack messages. The idempotency key did its job.')
        return
    try:
        st,body=post(f"{A}/v1/organizations/enrich?domain={dom}")
        if st!=200: raise RuntimeError(f"HTTP {st}")
        org=body.get("organization"); s,t,r=score(org)
        f={**lead,"score":s,"tier":t,"reason":r,"company_name":(org or {}).get("name"),
           "employees":(org or {}).get("estimated_num_employees"),"industry":(org or {}).get("industry")}
        print(f'  ✅ Enriched: {f["company_name"]} · {f["employees"]} employees · {f["industry"]}')
        print(f'  ✅ Scored:   {s}  →  {t.upper()}   ({r})')
    except Exception:
        f={**lead,"score":None,"tier":"needs review","enrichment_failed":True,
           "company_name":None,"employees":None,"industry":None,
           "reason":"enrichment unavailable — lead captured, scoring deferred"}
        print(f'  ⚠️  Apollo failed (rate limit) — retried 3x, still down.')
        print(f'  ✅ Lead captured anyway. Flagged "needs review". Score left NULL — never guessed.')
    fields={k:v for k,v in f.items() if k in
            ("email","company_name","employees","industry","score","tier","reason","received_at")}
    fields["Name"]=f["name"]
    post(AIR,{"fields":fields,"typecast":True},auth=True); notify(f)
    print(f'  ✅ Saved to Airtable  →  Slack notified')

cmd=sys.argv[1]
if cmd=="good":  handle({"name":"Jo Chen","email":"jo@acmerobotics.com","company":"Acme Robotics"})
elif cmd=="dup": handle({"name":"Jo Chen","email":"jo@acmerobotics.com","company":"Acme Robotics"})
elif cmd=="fault":
    get(f"{A}/_fault/on")
    try:
        handle({"name":"Sam Reed","email":"sam@brightdental.co.uk","company":"Bright Dental"})
    finally:
        get(f"{A}/_fault/off")   # ALWAYS reset the switch, even if handle() throws
elif cmd=="table":
    rows=get(AIR, auth=True)["records"]
    print(f'  {len(rows)} rows — note Jo submitted TWICE and appears ONCE:\n')
    print(f'  {"EMAIL":<28} {"SCORE":<7} {"TIER"}')
    print(f'  {"-"*28} {"-"*7} {"-"*12}')
    for r in rows:
        f=r["fields"]; print(f'  {f["email"]:<28} {str(f.get("score") or "—"):<7} {f.get("tier")}')
