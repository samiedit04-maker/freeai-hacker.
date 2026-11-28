# FREEAI HACKER V3 — Web AI + Video Studio

A responsive browser-based Streamlit workspace with multi-provider chat and text-to-video / image-to-video through a ComfyUI server.

## Included

- Web UI: AI Chat, Video Studio, Discovery, Providers, Usage & Costs, Settings.
- Chat connectors: OpenAI-compatible APIs (including Ollama and compatible official endpoints), Anthropic Messages API, Google Gemini.
- Automatic fallback across configured providers after provider errors/rate limits.
- Local usage/cost estimates.
- Official provider discovery links.
- Video workflow submission to ComfyUI: image upload, prompt substitution, job polling, output download and preview.
- Dockerfile and docker-compose for web deployment.

## Important

This does not unlock paid subscriptions or proprietary premium modes. It uses only APIs/accounts and local software you are authorized to use. The discovery catalog is a curated set of official links, not live verification of current free tiers or remaining quotas. Free offers and model availability change.

The ComfyUI integration is real but requires you to provide a ComfyUI API-format workflow compatible with a video-generation extension/model installed on your ComfyUI server. There is no single universal workflow that works with every video model. Higgsfield has no connector in this starter; use its official product/API access if available to your account.

## Local installation

Python 3.10+:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Connect chat providers

1. Set API keys in server environment variables or `.streamlit/secrets.toml`.
2. Open Providers in the app.
3. Enable the provider and enter its exact model ID and official API base URL.
4. Configure accurate per-million token prices; sample zeroes are placeholders, not proof of free use.

Environment variable names:
- `GEMINI_API_KEY`
- `ANTHROPIC_API_KEY`
- `OPENAI_API_KEY`
- `XAI_API_KEY`
- `DEEPSEEK_API_KEY`

Ollama local:
```bash
ollama pull llama3.2
ollama serve
```
The default local endpoint is `http://localhost:11434/v1`.

## Set up video generation with ComfyUI

1. Install [ComfyUI](https://github.com/comfyanonymous/ComfyUI) on a computer with suitable GPU/hardware.
2. Install a compatible video workflow/model extension (for example a supported image-to-video or text-to-video workflow).
3. Start ComfyUI, normally at `http://127.0.0.1:8188`.
4. In FREEAI HACKER V3, open Video Studio.
5. Export your ComfyUI workflow using **Save (API Format)** and upload the JSON file.
6. Put the literal `__PROMPT__` in the positive prompt text node in the workflow.
7. For image-to-video, connect a Load Image node and set its image field to the literal `__IMAGE__`.
8. Upload a starting image in Video Studio, then submit.

The app replaces those exact placeholders recursively in the workflow JSON. It submits to `/prompt`, polls `/history/{prompt_id}`, and retrieves outputs from `/view`. If your workflow uses a different node/input structure, edit the exported API JSON to include the placeholders.

ComfyUI API endpoints used:
- `POST /upload/image`
- `POST /prompt`
- `GET /history/{prompt_id}`
- `GET /view`

Some custom video workflows output files in a nonstandard way or store outputs outside the usual `videos`, `gifs`, or `images` output arrays. In that case, inspect the job in ComfyUI and adapt `freeai/video.py`'s `extract_media()` for that workflow.

## Web deployment with Docker

```bash
docker compose up --build -d
```

The web app will be available on port 8501. For remote use:
- Put it behind HTTPS and an authenticated reverse proxy.
- Never expose ComfyUI's port publicly; connect through a private network or secured tunnel.
- Add application authentication, per-user usage isolation, request limits, CSRF/session protections, encrypted secrets, and budget caps before multi-user production use.
- Keep API keys in the server environment or secret manager.

## Costs and quota transparency

The usage page tracks requests and estimated token costs from local app activity. Most providers do not expose remaining quota through one standard API. This starter does not claim to know remaining quota unless a provider-specific quota integration is implemented. No automatic purchases, subscriptions, quota evasion, or credential sharing are performed.
