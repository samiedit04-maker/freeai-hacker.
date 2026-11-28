import json, time, uuid, requests
from pathlib import Path

class ComfyUIClient:
    def __init__(self, base_url, timeout=30):
        self.base=base_url.rstrip("/")
        self.http=requests.Session()
        self.timeout=timeout

    def upload_image(self, data, filename):
        files={"image":(filename,data,"application/octet-stream")}
        r=self.http.post(self.base+"/upload/image",files=files,timeout=self.timeout)
        r.raise_for_status()
        payload=r.json()
        return payload.get("name",filename)

    def submit(self, workflow):
        payload={"prompt":workflow,"client_id":str(uuid.uuid4())}
        r=self.http.post(self.base+"/prompt",json=payload,timeout=self.timeout)
        r.raise_for_status()
        data=r.json()
        if data.get("error"):raise RuntimeError(str(data["error"]))
        pid=data.get("prompt_id")
        if not pid:raise RuntimeError("ComfyUI did not return a prompt_id: "+str(data))
        return pid

    def history(self, prompt_id):
        r=self.http.get(f"{self.base}/history/{prompt_id}",timeout=self.timeout)
        r.raise_for_status()
        data=r.json()
        return data.get(prompt_id,data)

    def wait(self,prompt_id,timeout_seconds=900,poll_seconds=3):
        start=time.time()
        while time.time()-start<timeout_seconds:
            h=self.history(prompt_id)
            if h and (h.get("outputs") or h.get("status",{}).get("completed")):
                return h
            time.sleep(poll_seconds)
        raise TimeoutError("ComfyUI job timed out. Check its queue/history in ComfyUI.")

    def fetch_output(self,item):
        params={"filename":item["filename"],"subfolder":item.get("subfolder",""),"type":item.get("type","output")}
        r=self.http.get(self.base+"/view",params=params,timeout=120)
        r.raise_for_status()
        return r.content

def load_workflow(raw):
    if hasattr(raw,"read"):raw=raw.read()
    if isinstance(raw,bytes):raw=raw.decode("utf-8")
    data=json.loads(raw)
    if not isinstance(data,dict):raise ValueError("Workflow must be a JSON object exported in ComfyUI API format.")
    return data

def prepare_workflow(workflow,prompt,image_name=None):
    # Replace exact string placeholders recursively in ComfyUI API-format workflow.
    def walk(x):
        if isinstance(x,dict):return {k:walk(v) for k,v in x.items()}
        if isinstance(x,list):return [walk(v) for v in x]
        if isinstance(x,str):
            x=x.replace("__PROMPT__",prompt)
            if image_name is not None:x=x.replace("__IMAGE__",image_name)
            return x
        return x
    result=walk(workflow)
    serialized=json.dumps(result)
    if "__PROMPT__" in serialized:raise ValueError("No __PROMPT__ placeholder was replaced.")
    if image_name is not None and "__IMAGE__" in serialized:raise ValueError("No __IMAGE__ placeholder was replaced. Set the Load Image node image value to __IMAGE__.")
    return result

def extract_media(history,prompt_id=None):
    outputs=history.get("outputs",{}) if isinstance(history,dict) else {}
    found=[]
    for node_id,node in outputs.items():
        if not isinstance(node,dict):continue
        for key in ("videos","gifs","images"):
            for item in node.get(key,[]) or []:
                if isinstance(item,dict) and item.get("filename"):
                    found.append(item)
    # Avoid duplicate file entries
    seen=set(); unique=[]
    for x in found:
        k=(x.get("filename"),x.get("subfolder"),x.get("type"))
        if k not in seen:seen.add(k);unique.append(x)
    return unique
