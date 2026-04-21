# CoCoBun AI – Storybook Microservices

This repository is a public showcase of a larger private multimodal storytelling project. Proprietary code and internal infrastructure details are omitted.

Story Worker (Vertex AI) + Image Worker (ComfyUI) + ComfyUI engine. Each service runs in its own Docker container.

## Layout
- **story_worker/** – `POST /generate`: story params → story + `image_generation` JSON.
- **image_worker/** – `POST /generate-images`: story JSON + style/seed → image paths (via ComfyUI).
- **comfyui/** – Image generation engine (Flux + LoRA models).
- **docs/api-contract.md** – Request/response schemas.

## Quick Start

```bash
cd cocobunai_micro
docker compose up -d
```

Three services will start:
- Story Worker → `http://localhost:8001`
- Image Worker → `http://localhost:8002`
- ComfyUI → `http://localhost:8188`

### Story Only (no images)
```bash
curl -X POST http://localhost:8001/generate \
  -H "Content-Type: application/json" \
  -d '{"age":5,"animal_type":"little white rabbit","story_type":"adventure_fantasy"}'
```

### Full Flow (Story + Images)
```bash
# 1. Generate story
curl -X POST http://localhost:8001/generate \
  -H "Content-Type: application/json" \
  -d '{"age":5,"animal_type":"little white rabbit","story_type":"adventure_fantasy"}'

# 2. Pass story output to image worker
curl -X POST http://localhost:8002/generate-images \
  -H "Content-Type: application/json" \
  -d '{"story_output": <story_response>, "style_name": "disney"}'
```

## API Docs (Workbench)
- Story Worker: `https://<workbench-url>/proxy/8001/docs`
- Image Worker: `https://<workbench-url>/proxy/8002/docs`

## Environment

| Variable | Used by | Default |
|----------|---------|---------|
| `PORT` | story_worker, image_worker | `8001`, `8002` |
| `ROOT_PATH` | story_worker, image_worker | (empty) |
| `COMFY_HOST` | image_worker | `http://comfyui:8188` |
| `GCP_PROJECT_ID` | story_worker | `399874538613` |
| `GCP_LOCATION` | story_worker | `us-west1` |
| `GOOGLE_APPLICATION_CREDENTIALS` | story_worker | `/secrets/story-key.json` |

## Health
- `GET http://localhost:8001/health` – Story Worker
- `GET http://localhost:8002/health` – Image Worker (+ ComfyUI status)

## Models Required (ComfyUI)
| File | Directory |
|------|-----------|
| `flux1-schnell-Q3_K_S.gguf` | `comfyui/models/unet/` |
| `t5xxl_fp8_e4m3fn.safetensors` | `comfyui/models/clip/` |
| `clip_l.safetensors` | `comfyui/models/clip/` |
| `Flux1 Vae.safetensors` | `comfyui/models/vae/` |
| `Jisney_style_flux.safetensors` | `comfyui/models/loras/` |
| `coco_v1.safetensors` | `comfyui/models/loras/` |
| `minimalist_flat_illustration_nbm.safetensors` | `comfyui/models/loras/` |

## Deploy to Another VM
1. Clone this repo
2. Download models to `comfyui/models/`
3. Add GCP service account key to `secrets/`
4. Run: `docker compose up -d`