import time
from freeai.providers import enabled_providers,secret
class Router:
 def __init__(self,cfg):self.providers=enabled_providers(cfg)
 def ordered(self,strategy):
  p=list(self.providers)
  if strategy=="Local first":p.sort(key=lambda x:(not x.get("local",False),x.get("priority",99)))
  elif strategy=="Lowest estimated cost":p.sort(key=lambda x:(float(x.get("input_per_1m",0))+float(x.get("output_per_1m",0)),x.get("priority",99)))
  elif strategy=="Best available":p.sort(key=lambda x:(not x.get("local",False),float(x.get("input_per_1m",0))+float(x.get("output_per_1m",0)),x.get("priority",99)))
  else:p.sort(key=lambda x:x.get("priority",99))
  return p
 def complete(self,prompt,system,strategy):
  if not self.providers:raise RuntimeError("No configured provider. Enable Ollama or configure an official API key.")
  errors=[]
  for p in self.ordered(strategy):
   start=time.time()
   try:
    if p["type"]=="openai_compatible":r=self.openai(p,prompt,system)
    elif p["type"]=="anthropic":r=self.anthropic(p,prompt,system)
    elif p["type"]=="gemini":r=self.gemini(p,prompt,system)
    else:raise ValueError("Unsupported provider type")
    elapsed=time.time()-start; it=int(r.get("input_tokens") or max(1,len(prompt+system)//4)); ot=int(r.get("output_tokens") or max(1,len(r["text"])//4))
    cost=it*float(p.get("input_per_1m",0))/1e6+ot*float(p.get("output_per_1m",0))/1e6
    return {"text":r["text"],"provider":p["name"],"model":p["model"],"input_tokens":it,"output_tokens":ot,"tokens":it+ot,"cost_usd":cost,"latency_s":elapsed}
   except Exception as e:errors.append(f'{p.get("name")}: {str(e)[:250]}')
  raise RuntimeError("All configured providers failed:\n- "+"\n- ".join(errors))
 def openai(self,p,prompt,system):
  from openai import OpenAI
  c=OpenAI(api_key=secret(p.get("api_key_env","")) or "ollama",base_url=p["base_url"],timeout=90,max_retries=0)
  r=c.chat.completions.create(model=p["model"],messages=[{"role":"system","content":system},{"role":"user","content":prompt}])
  u=r.usage
  return {"text":r.choices[0].message.content or "","input_tokens":getattr(u,"prompt_tokens",None),"output_tokens":getattr(u,"completion_tokens",None)}
 def anthropic(self,p,prompt,system):
  import anthropic
  c=anthropic.Anthropic(api_key=secret(p["api_key_env"]),timeout=90,max_retries=0)
  r=c.messages.create(model=p["model"],max_tokens=int(p.get("max_tokens",2048)),system=system,messages=[{"role":"user","content":prompt}])
  return {"text":"".join(x.text for x in r.content if getattr(x,"type",None)=="text"),"input_tokens":r.usage.input_tokens,"output_tokens":r.usage.output_tokens}
 def gemini(self,p,prompt,system):
  from google import genai
  c=genai.Client(api_key=secret(p["api_key_env"]))
  r=c.models.generate_content(model=p["model"],contents=prompt,config={"system_instruction":system})
  u=getattr(r,"usage_metadata",None)
  return {"text":r.text or "","input_tokens":getattr(u,"prompt_token_count",None),"output_tokens":getattr(u,"candidates_token_count",None)}
