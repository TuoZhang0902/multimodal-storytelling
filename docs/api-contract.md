# API Contract – Storybook Microservices

## Overview

- **API Gateway**: Single entry for frontend. Calls Story Worker → Image Worker, returns combined response.
- **Story Worker**: Input = story params → Output = story + `image_generation` JSON (no file write).
- **Image Worker**: Input = story JSON + style/seed → Output = image paths (from ComfyUI).
- **ComfyUI**: Runs separately; Image Worker calls it via `COMFY_HOST`.

---

## 1. Story Worker

**POST** `http://story-worker:8001/generate`

**Request body:**
```json
{
  "age": 5,
  "language": "en",
  "theme_tags": ["courage", "friendship"],
  "animal_type": "little white rabbit",
  "character_type": "brave explorer",
  "story_type": "adventure_fantasy",
  "gender_preference": "neutral",
  "specific_topic": null
}
```

**Response (200):**
```json
{
  "title": "The Rabbit's Adventure",
  "story": "Once upon a time...",
  "summary": "A short summary.",
  "word_count": 350,
  "image_generation": {
    "character_blueprint": {
      "species": "little white rabbit",
      "appearance": "...",
      "outfit": "...",
      "age_appearance": "young",
      "personality_visual": "brave",
      "gender_markers": { "primary": "...", "secondary": "...", "pronouns": "they" },
      "color_palette": { "hair": "...", "eyes": "...", "primary_outfit": "...", "secondary_outfit": "...", "accent_color": "..." }
    },
    "scenes": [
      {
        "frame": 1,
        "story_text": "First scene text.",
        "scene_content": {
          "character_action": "...",
          "character_expression": "...",
          "character_facing": "...",
          "location": "...",
          "environment": "...",
          "props": [],
          "atmosphere": "..."
        }
      }
    ]
  }
}
```

---

## 2. Image Worker

**POST** `http://image-worker:8002/generate-images`

**Request body:**
```json
{
  "story_output": { /* full Story Worker response */ },
  "style_name": "disney",
  "seed": 123456789,
  "variation_level": "moderate",
  "force_diversity": true,
  "filename_prefix": "story_abc"
}
```

**Response (200):**
```json
{
  "title": "The Rabbit's Adventure",
  "style_name": "disney",
  "images": [
    {
      "frame": 1,
      "text": "First scene text.",
      "image_paths": ["output/story_abc_disney_scene_01_00001_.png"]
    }
  ]
}
```

`image_paths`: paths relative to ComfyUI output (or full URL if gateway serves them).

---

## 3. API Gateway (frontend)

**POST** `http://api:8000/storybook/generate`

**Request body:** Same as Story Worker (story params) plus optional:
```json
{
  "age": 5,
  "language": "en",
  "theme_tags": ["courage"],
  "animal_type": "little white rabbit",
  "character_type": "brave explorer",
  "story_type": "adventure_fantasy",
  "gender_preference": "neutral",
  "specific_topic": null,
  "style_name": "disney",
  "variation_level": "moderate",
  "force_diversity": true,
  "seed": null
}
```

**Response (200):**
```json
{
  "title": "...",
  "text": "...",
  "summary": "...",
  "word_count": 400,
  "segments": [
    { "frame": 1, "text": "...", "image_paths": ["output/..."] }
  ]
}
```

Frontend can use `image_paths` as relative paths and prepend base URL (e.g. `http://api/files/`) to display images.

---

## 4. Health checks

- **GET** `http://story-worker:8001/health` → `{"status":"ok"}`
- **GET** `http://image-worker:8002/health` → `{"status":"ok","comfyui":"ok"}` (or `"comfyui":"unavailable"`)
- **GET** `http://api:8000/health` → `{"status":"ok"}`
