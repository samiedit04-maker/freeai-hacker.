import json
from pathlib import Path
from datetime import datetime,timezone
PATH=Path(__file__).resolve().parent.parent/"data"/"usage.json"
def read_usage():
 if not PATH.exists():return []
 try:return json.loads(PATH.read_text())
 except Exception:return []
def record_usage(r):
 rows=read_usage();rows.append({"timestamp":datetime.now(timezone.utc).isoformat(timespec="seconds"),"provider":r["provider"],"model":r["model"],"input_tokens":r["input_tokens"],"output_tokens":r["output_tokens"],"total_tokens":r["tokens"],"estimated_cost_usd":round(r["cost_usd"],8),"latency_seconds":round(r["latency_s"],3)})
 PATH.parent.mkdir(parents=True,exist_ok=True);PATH.write_text(json.dumps(rows,indent=2))
def summarize(rows):
 return {"requests":len(rows),"tokens":sum(int(x.get("total_tokens",0)) for x in rows),"cost_usd":sum(float(x.get("estimated_cost_usd",0)) for x in rows)}
