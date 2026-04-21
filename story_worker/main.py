"""
Story Worker - FastAPI service.
POST /generate: story params -> story + image_generation JSON (no file write).
"""
import os
import time
import logging
import traceback
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from story_worker.story_generation import StoryGenerator
from story_worker.models import StoryRequest

# ==================== Logging ====================

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("story_worker.log", encoding="utf-8"),
    ]
)
logger = logging.getLogger("story_worker")

# ==================== App ====================

# 默认空字符串 = 本地/Docker 直接访问没问题
# Workbench 里设 ROOT_PATH=/proxy/8001 让 /docs 正常工作
root_path = os.environ.get("ROOT_PATH", "")

app = FastAPI(
    title="Story Worker",
    version="1.0.0",
    root_path=root_path,
)

generator = StoryGenerator()
logger.info(f"✅ StoryGenerator initialized")


class GenerateRequest(BaseModel):
    age: int = 5
    language: str = "en"
    theme_tags: Optional[List[str]] = None
    animal_type: Optional[str] = "little white rabbit"
    character_type: Optional[str] = "brave explorer"
    story_type: str = "adventure_fantasy"
    gender_preference: str = "neutral"
    specific_topic: Optional[str] = None


# ==================== Middleware: request/response logging ====================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    t0 = time.time()
    rid = f"req_{int(t0*1000) % 100000}"

    logger.info(f"[{rid}] ➡️  {request.method} {request.url.path}")

    try:
        response = await call_next(request)
        elapsed = time.time() - t0
        logger.info(f"[{rid}] ⬅️  {response.status_code} ({elapsed:.2f}s)")
        return response
    except Exception as e:
        elapsed = time.time() - t0
        logger.error(f"[{rid}] ❌ UNHANDLED ({elapsed:.2f}s): {e}\n{traceback.format_exc()}")
        return JSONResponse(status_code=500, content={"error": str(e), "request_id": rid})


# ==================== Routes ====================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "story-worker",
        "model": str(getattr(generator, "model", "unknown")),
    }


@app.post("/generate")
def generate(req: GenerateRequest):
    """Generate story + image_generation JSON only. No file write."""
    rid = f"gen_{int(time.time()*1000) % 100000}"
    logger.info(f"[{rid}] 📖 Generate: age={req.age}, lang={req.language}, "
                f"type={req.story_type}, animal={req.animal_type}, gender={req.gender_preference}")

    t0 = time.time()
    try:
        request = StoryRequest(
            age=req.age,
            language=req.language,
            theme_tags=req.theme_tags,
            animal_type=req.animal_type,
            character_type=req.character_type,
            story_type=req.story_type,
            gender_preference=req.gender_preference,
            specific_topic=req.specific_topic,
        )


        # Call Vertex AI
        logger.info(f"[{rid}] 🚀 Calling Vertex AI...")
        response = generator.generate_story(request)
        elapsed = time.time() - t0

        result = generator.response_to_dict(response)
        scenes = result.get("image_generation", {}).get("scenes", [])
        logger.info(f"[{rid}] ✅ Done in {elapsed:.1f}s: "
                     f"title='{result.get('title', '?')}', "
                     f"words={result.get('word_count', '?')}, "
                     f"scenes={len(scenes)}")

        return result

    except Exception as e:
        elapsed = time.time() - t0
        logger.error(f"[{rid}] ❌ FAILED after {elapsed:.1f}s: {e}")
        logger.error(f"[{rid}] 🔍 Traceback:\n{traceback.format_exc()}")

        # 返回详细错误信息（开发期），上线后可以去掉 traceback
        raise HTTPException(
            status_code=500,
            detail={
                "error": str(e),
                "request_id": rid,
                "elapsed": round(elapsed, 1),
                "traceback": traceback.format_exc(),
            }
        )


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", "8001"))
    logger.info(f"🚀 Starting on port {port}, root_path={root_path}")
    uvicorn.run(app, host="0.0.0.0", port=port)