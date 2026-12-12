# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:raise ValueError("invalid text")
    return x
import sqlite3
def normalize(x):
    t=num(x["at"]);models=[];seen=set()
    for m in rows(x["models"],256):
        name=text(m["name"],200)
        if name in seen or any(ord(c)<32 for c in name):raise ValueError("invalid model name")
        seen.add(name);models.append({"name":name,"size_bytes":num(m["size"],0,2**63-1),"vram_bytes":num(m["size_vram"],0,2**63-1)})
    return {"at":t,"models":sorted(models,key=lambda m:m["name"]),"reported_vram_bytes":sum(m["vram_bytes"] for m in models),"reported_model_bytes":sum(m["size_bytes"] for m in models)}
def run(d,db=":memory:"):
    budget=num(d["vram_budget_bytes"],1,2**63-1);warn=num(d["warning_bp"],0,10000);crit=num(d["critical_bp"],1,10000);retain=num(d["retain"],2,1000)
    if warn>=crit:raise ValueError("invalid threshold")
    c=sqlite3.connect(db,timeout=5)
    try:
        c.execute("CREATE TABLE IF NOT EXISTS samples(at INTEGER PRIMARY KEY,payload TEXT NOT NULL)");c.commit()
        with c:
            c.execute("BEGIN IMMEDIATE")
            prev=c.execute("SELECT payload FROM samples ORDER BY at DESC LIMIT 1").fetchone();prev=json.loads(prev[0]) if prev else None;events=[]
            for x in rows(d["samples"],1000):
                r=normalize(x)
                if prev and r["at"]<=prev["at"]:raise ValueError("stale observation")
                names={m["name"] for m in r["models"]};old={m["name"] for m in prev["models"]} if prev else set()
                events.append({"at":r["at"],"loaded":sorted(names-old),"unloaded":sorted(old-names)})
                c.execute("INSERT INTO samples VALUES(?,?)",(r["at"],json.dumps(r)));prev=r
            c.execute("DELETE FROM samples WHERE at NOT IN (SELECT at FROM samples ORDER BY at DESC LIMIT ?)",(retain,))
            hist=[json.loads(v) for v, in c.execute("SELECT payload FROM samples ORDER BY at")]
            if not hist:return {"latest":None,"history":[],"events":events}
            latest=dict(hist[-1]);bp=latest["reported_vram_bytes"]*10000//budget
            latest.update(pressure_bp=bp,state="critical" if latest["reported_vram_bytes"]*10000>=budget*crit else "warning" if latest["reported_vram_bytes"]*10000>=budget*warn else "normal")
            return {"latest":latest,"history":[{"at":x["at"],"reported_vram_bytes":x["reported_vram_bytes"]} for x in hist],"events":events}
    finally:c.close()
