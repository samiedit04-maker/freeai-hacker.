import os
def secret(name):
 if not name:return ""
 val=os.getenv(name,"")
 if val:return val
 try:
  import streamlit as st
  return str(st.secrets.get(name,""))
 except Exception:return ""
def enabled_providers(cfg):
 out=[]
 for p in cfg.get("providers",[]):
  if not p.get("enabled"):continue
  t=p.get("type")
  if t=="openai_compatible" and p.get("base_url") and p.get("model") and (p.get("local") or secret(p.get("api_key_env",""))):out.append(p)
  elif t in ("anthropic","gemini") and p.get("model") and secret(p.get("api_key_env","")):out.append(p)
 return out
