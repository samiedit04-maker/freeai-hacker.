import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PATH=ROOT/"data"/"config.json"
DEFAULT={
 "system_prompt":"You are a helpful, accurate AI assistant. Be transparent about uncertainty.",
 "video":{"comfyui_url":"http://127.0.0.1:8188"},
 "providers":[
  {"name":"Ollama local","type":"openai_compatible","base_url":"http://localhost:11434/v1","api_key_env":"","model":"llama3.2","enabled":True,"local":True,"input_per_1m":0,"output_per_1m":0,"priority":1},
  {"name":"Gemini","type":"gemini","api_key_env":"GEMINI_API_KEY","model":"gemini-2.0-flash","enabled":False,"local":False,"input_per_1m":0,"output_per_1m":0,"priority":2},
  {"name":"Anthropic Claude","type":"anthropic","api_key_env":"ANTHROPIC_API_KEY","model":"claude-3-5-haiku-latest","enabled":False,"local":False,"input_per_1m":0,"output_per_1m":0,"priority":3},
  {"name":"OpenAI","type":"openai_compatible","base_url":"https://api.openai.com/v1","api_key_env":"OPENAI_API_KEY","model":"gpt-4.1-mini","enabled":False,"local":False,"input_per_1m":0,"output_per_1m":0,"priority":4},
  {"name":"xAI Grok","type":"openai_compatible","base_url":"https://api.x.ai/v1","api_key_env":"XAI_API_KEY","model":"grok-3-mini","enabled":False,"local":False,"input_per_1m":0,"output_per_1m":0,"priority":5},
  {"name":"DeepSeek","type":"openai_compatible","base_url":"https://api.deepseek.com/v1","api_key_env":"DEEPSEEK_API_KEY","model":"deepseek-chat","enabled":False,"local":False,"input_per_1m":0,"output_per_1m":0,"priority":6}
 ]}
def load_config():
 PATH.parent.mkdir(parents=True,exist_ok=True)
 if PATH.exists():
  try:
   x=json.loads(PATH.read_text()); x.setdefault("video",DEFAULT["video"]); x.setdefault("providers",DEFAULT["providers"]); x.setdefault("system_prompt",DEFAULT["system_prompt"]); return x
  except Exception: pass
 save_config(DEFAULT); return DEFAULT
def save_config(x):
 PATH.parent.mkdir(parents=True,exist_ok=True); PATH.write_text(json.dumps(x,indent=2))
def config_json(x): return json.dumps(x,indent=2)
