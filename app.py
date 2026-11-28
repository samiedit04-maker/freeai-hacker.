import streamlit as st
from freeai.config import load_config, save_config, config_json
from freeai.router import Router
from freeai.usage import read_usage, record_usage, summarize
from freeai.discovery import catalog
from freeai.video import ComfyUIClient, load_workflow, prepare_workflow, extract_media, download_media

st.set_page_config(page_title="FREEAI HACKER V3", page_icon="☠️", layout="wide")
st.markdown("""
<style>
.stApp{background:#080b10;color:#e8eef7}
[data-testid="stSidebar"]{background:#101722}
h1,h2,h3{color:#64f5b5!important}
.stButton>button{border:1px solid #39d99a;background:#10251e;color:#c9ffe7;border-radius:10px}
[data-testid="stMetric"]{background:#101722;border:1px solid #26394b;padding:12px;border-radius:12px}
.stChatMessage{border:1px solid #26394b;border-radius:14px}
div[data-testid="stFileUploader"]{border:1px dashed #39d99a;border-radius:12px;padding:8px}
</style>
""", unsafe_allow_html=True)

cfg = load_config()
if "history" not in st.session_state: st.session_state.history=[]
if "system_prompt" not in st.session_state: st.session_state.system_prompt=cfg.get("system_prompt","You are a helpful AI assistant.")

with st.sidebar:
    st.title("☠️ FREEAI HACKER")
    st.caption("V3 · ALL-IN-ONE AI STUDIO")
    page=st.radio("Workspace",["AI Chat","Video Studio","Discovery","Providers","Usage & costs","Settings"])
    st.divider()
    st.caption("Server-side credentials · Local and official API connections")

if page=="AI Chat":
    st.title("AI CHAT HUB")
    st.caption("One interface for local models and official provider APIs.")
    left,right=st.columns([3,1])
    with left:
        st.session_state.system_prompt=st.text_area("System prompt / personality",st.session_state.system_prompt,height=90)
    with right:
        strategy=st.selectbox("Routing",["Best available","Local first","Lowest estimated cost","Configured order"])
        st.caption("Fallback tries only providers you have configured.")
    for m in st.session_state.history:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    prompt=st.chat_input("Message FREEAI HACKER…")
    if prompt:
        st.session_state.history.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            out=st.empty()
            try:
                result=Router(cfg).complete(prompt,st.session_state.system_prompt,strategy)
                answer=result["text"]; out.markdown(answer)
                st.caption(f'{result["provider"]} · {result["model"]} · {result["latency_s"]:.2f}s · estimated ${result["cost_usd"]:.6f}')
                record_usage(result)
            except Exception as e:
                answer=f"**No configured provider succeeded.**\n\n{e}\n\nConfigure a provider or run Ollama locally."
                out.markdown(answer)
        st.session_state.history.append({"role":"assistant","content":answer})

elif page=="Video Studio":
    st.title("VIDEO STUDIO")
    st.caption("Text-to-video and image-to-video through your own ComfyUI server.")
    st.info("This version provides a real ComfyUI API connector. You must install ComfyUI and import a compatible video workflow in API format. No paid service is unlocked or bypassed.")
    base=st.text_input("ComfyUI server URL",cfg.get("video",{}).get("comfyui_url","http://127.0.0.1:8188"))
    mode=st.segmented_control("Generation mode",["Text-to-video","Image-to-video"],default="Text-to-video")
    prompt=st.text_area("Video prompt",placeholder="Describe subject, movement, camera, lighting, style…",height=110)
    image_file=None
    if mode=="Image-to-video":
        image_file=st.file_uploader("Starting image",type=["png","jpg","jpeg","webp"])
    c1,c2=st.columns(2)
    with c1:
        workflow_file=st.file_uploader("ComfyUI API workflow JSON",type=["json"],help="Export from ComfyUI using Save (API Format).")
    with c2:
        st.caption("Workflow JSON must contain placeholders described in README: __PROMPT__, __IMAGE__, and optionally __SEED__.")
    if st.button("Generate video",type="primary",disabled=not (prompt.strip() and workflow_file and (mode=="Text-to-video" or image_file))):
        try:
            workflow=load_workflow(workflow_file.getvalue())
            client=ComfyUIClient(base)
            uploaded_name=None
            if image_file:
                uploaded_name=client.upload_image(image_file.getvalue(),image_file.name)
            prepared=prepare_workflow(workflow,prompt,uploaded_name)
            with st.spinner("Submitting workflow to ComfyUI…"):
                prompt_id=client.submit(prepared)
            st.success(f"Workflow submitted. Job ID: {prompt_id}")
            st.write("ComfyUI is processing your generation. You can wait here or check the job in ComfyUI.")
            wait=st.checkbox("Wait for completion (may take several minutes)",value=True)
            if wait:
                with st.spinner("Waiting for ComfyUI…"):
                    history=client.wait(prompt_id,timeout_seconds=900)
                media=extract_media(history,prompt_id)
                if not media:
                    st.warning("Job completed, but no standard video/image output was found. Inspect the job in ComfyUI.")
                else:
                    for item in media:
                        data=client.fetch_output(item)
                        name=item.get("filename","generated_output")
                        mime="video/mp4" if name.lower().endswith(".mp4") else "image/gif" if name.lower().endswith(".gif") else "image/png"
                        st.download_button(f"Download {name}",data,file_name=name,mime=mime)
                        if mime.startswith("video/"):
                            st.video(data)
                        elif mime=="image/gif":
                            st.image(data)
                        else:
                            st.image(data)
            else:
                st.info(f"Open ComfyUI history and inspect job {prompt_id} when it finishes.")
        except Exception as e:
            st.error(f"Video generation failed: {e}")
    st.markdown("**Workflow setup:** in ComfyUI, build/import a video workflow, use a text node containing `__PROMPT__`, and for image-to-video connect a Load Image node whose image value is `__IMAGE__`. Export with **Save (API Format)**.")
    st.markdown("[ComfyUI documentation](https://docs.comfy.org/) · [ComfyUI GitHub](https://github.com/comfyanonymous/ComfyUI)")

elif page=="Discovery":
    st.title("FREE ACCESS DISCOVERY")
    st.warning("Free tiers, trials, model availability, regions, and quotas change. These are official entry points, not a live guarantee of free access.")
    for x in catalog():
        with st.container(border=True):
            a,b=st.columns([4,1])
            with a:
                st.subheader(x["name"]); st.write(x["note"]); st.caption(f'{x["category"]} · {x["access"]}')
            with b: st.link_button("Official page",x["url"])

elif page=="Providers":
    st.title("PROVIDER CONNECTIONS")
    st.markdown("Configure OpenAI-compatible APIs, Anthropic, Gemini, and Ollama. Use exact endpoint/model IDs from provider documentation.")
    st.warning("Keys must be set as server environment variables or Streamlit secrets. Never paste keys into frontend code or commit them.")
    st.code("cp .env.example .env  # then export the variables in your server environment",language="bash")
    raw=st.text_area("Provider configuration JSON",config_json(cfg),height=460)
    if st.button("Save configuration"):
        try:
            import json
            data=json.loads(raw)
            if not isinstance(data.get("providers"),list): raise ValueError("Expected providers array.")
            save_config(data); st.success("Saved locally."); st.rerun()
        except Exception as e: st.error(str(e))

elif page=="Usage & costs":
    st.title("USAGE & COSTS")
    rows=read_usage(); s=summarize(rows)
    a,b,c=st.columns(3)
    a.metric("Requests",s["requests"]); b.metric("Tokens",f'{s["tokens"]:,}'); c.metric("Estimated cost",f'${s["cost_usd"]:.6f}')
    st.caption("Costs depend on accurate configured prices. Unknown prices are not proof of free use.")
    if rows: st.dataframe(rows[-300:],use_container_width=True)
    else: st.info("No requests recorded yet.")

elif page=="Settings":
    st.title("SETTINGS & DEPLOYMENT")
    st.markdown("""
### Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
### Run ComfyUI
Install ComfyUI on a machine with compatible hardware, start its server, and enter its URL in Video Studio. For remote hosting, protect ComfyUI behind authentication and a private network or reverse proxy.

### Public deployment checklist
Add authentication, HTTPS, per-user quotas, request limits, encrypted secret storage, audit logs, and per-user data isolation. This starter is a single-user application and should not be exposed publicly as-is.
""")
    st.subheader("What is and isn't included")
    st.write("- Chat connectors: Ollama, OpenAI-compatible APIs, Anthropic, Gemini.")
    st.write("- Video: ComfyUI API workflow submission, image upload, job polling, and output retrieval.")
    st.write("- Free access discovery: curated official links; live quota discovery requires provider-specific integrations.")
    st.write("- No premium subscription bypass, credential theft, or automatic purchases.")
