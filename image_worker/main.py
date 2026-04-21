"""
Image Worker - FastAPI service.
POST /generate-images: story_output (JSON) + style/seed -> image paths from ComfyUI.
"""
"""
Image Worker - FastAPI service.

POST /generate-images:
  input: story_output (JSON) + style/seed/variation -> calls ComfyUI -> returns image paths per scene
  side-effect: persists run + image outputs to SQLite

GET /runs/{run_id}:
  query persisted results
"""

import os
import uuid
import time
from typing import Optional, Any, Dict, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import requests

from image_worker.image_service import generate_images_with_styles
from image_worker.comfy_workflow import COMFY_HOST
from image_worker.storage_sqlite import RunStore

app = FastAPI(
    title="Image Worker",
    version="1.0.0",
    root_path="/proxy/8002"
)

# DB location (you can override via env var COCOBUN_RUNS_DB)
DB_PATH = os.getenv("COCOBUN_RUNS_DB", "/home/jupyter/cocobunai_micro/image_data/runs.db")

# ✅ ComfyUI output dir for absolute paths (override via env var COMFY_OUTPUT_DIR)
COMFY_OUTPUT_DIR = os.getenv("COMFY_OUTPUT_DIR", "/home/jupyter/cocobunai_micro/comfyui/output")

store = RunStore(DB_PATH)

# ✅ Swagger default example request body (Pydantic v2)
EXAMPLE_REQUEST = {
    "story_output": {
        "title": "Test Story",
        "image_generation": {
            "character_blueprint": {
                "name": "Bunny",
                "species": "rabbit",
                "visual_traits": "cute, big eyes, soft fur",
                "outfit": "red scarf"
            },
            "scenes": [
                {
                    "frame": 1,
                    "story_text": "Bunny walks into a cozy room.",
                    "scene_content": {
                        "location": "a cozy room",
                        "time": "morning",
                        "character_action": "walking in",
                        "mood": "warm"
                    }
                }
            ]
        }
    },
    "style_name": "disney",
    "variation_level": "moderate",
    "force_diversity": True,
    "filename_prefix": "story"
}


class GenerateImagesRequest(BaseModel):
    story_output: Dict[str, Any]
    style_name: str = "disney"
    seed: Optional[int] = None
    variation_level: str = "moderate"
    force_diversity: bool = True
    filename_prefix: str = "story"

    # ✅ Pydantic v2: only use model_config (do NOT use class Config)
    model_config = {"json_schema_extra": {"example": EXAMPLE_REQUEST}}


class ImageItem(BaseModel):
    frame: Optional[int] = None
    text: str = ""
    image_paths: List[str] = []
    error: Optional[str] = None


@app.get("/health")
def health():
    comfy_ok = "unavailable"
    try:
        r = requests.get(f"{COMFY_HOST}/", timeout=2)
        comfy_ok = "ok" if r.status_code == 200 else "unavailable"
    except Exception:
        pass
    return {
        "status": "ok",
        "service": "image-worker",
        "comfyui": comfy_ok,
        "db_path": DB_PATH,
    }


@app.get("/runs/{run_id}")
def get_run(run_id: str):
    """Fetch persisted run info + image records from SQLite."""
    try:
        return store.get_run(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="run_id not found")


@app.post("/generate-images")
def generate_images(req: GenerateImagesRequest):
    """
    Accept Story Worker JSON, call ComfyUI, return image paths per scene.
    Also persists the run + outputs to SQLite.
    """
    seed = req.seed if req.seed is not None else int(time.time()) % 1000000000

    # Create run
    run_id = str(uuid.uuid4())
    store.create_run(
        run_id,
        params={
            "style_name": req.style_name,
            "seed": seed,
            "variation_level": req.variation_level,
            "force_diversity": req.force_diversity,
            "filename_prefix": req.filename_prefix,
        },
    )

    try:
        # Generate
        result = generate_images_with_styles(
            story_output=req.story_output,
            style_names=[req.style_name],
            seed=seed,
            filename_prefix=req.filename_prefix or "story",
            force_diversity=req.force_diversity,
            variation_level=req.variation_level,
        )
        style_results = result.get(req.style_name, [])

        # Persist records
        for r in style_results:
            frame = r.get("frame")
            story_text = r.get("story_text", "")
            frame_seed = r.get("seed")

            if "error" in r:
                store.add_image_record(
                    run_id=run_id,
                    frame=frame,
                    style=req.style_name,
                    uri=None,
                    seed=frame_seed,
                    error=r["error"],
                    meta={"story_text": story_text},
                )
                continue

            for p in (r.get("image_paths") or []):
                store.add_image_record(
                    run_id=run_id,
                    frame=frame,
                    style=req.style_name,
                    uri=str(p),
                    seed=frame_seed,
                    error=None,
                    meta={"story_text": story_text},
                )

        store.update_status(run_id, "DONE")

        # ✅ add absolute paths in response only
        def _to_abs_paths(paths: List[str]) -> List[str]:
            out = []
            for p in paths or []:
                fname = str(p).split("/")[-1]  # "output/xxx.png" -> "xxx.png"
                out.append(os.path.join(COMFY_OUTPUT_DIR, fname))
            return out

        # Response
        title = req.story_output.get("title", "Untitled")
        images: List[Dict[str, Any]] = [
            {
                "frame": r.get("frame"),
                "text": r.get("story_text", ""),
                "image_paths": r.get("image_paths", []) if "image_paths" in r else [],
                "image_abs_paths": _to_abs_paths(r.get("image_paths", [])) if "image_paths" in r else [],
                "error": r.get("error"),
            }
            for r in style_results
        ]

        return {
            "run_id": run_id,
            "title": title,
            "style_name": req.style_name,
            "seed": seed,
            "variation_level": req.variation_level,
            "images": images,
        }

    except FileNotFoundError as e:
        store.update_status(run_id, "FAILED")
        store.add_image_record(
            run_id,
            frame=None,
            style=req.style_name,
            uri=None,
            error=str(e),
            meta={"scope": "workflow"},
        )
        raise HTTPException(status_code=503, detail=f"Workflow not found: {e}")

    except Exception as e:
        store.update_status(run_id, "FAILED")
        store.add_image_record(
            run_id,
            frame=None,
            style=req.style_name,
            uri=None,
            error=str(e),
            meta={"scope": "run"},
        )
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)