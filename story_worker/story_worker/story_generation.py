#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Story generation using Vertex AI / Gemini."""

import os
import json
import re
import traceback
from dataclasses import asdict
from typing import Dict, Optional

import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig, HarmCategory, HarmBlockThreshold

SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}

from .config import (
    STORY_CATEGORIES,
    STORY_TYPE_MAPPING,
    GENDER_VISUAL_MARKERS,
    AGE_MATRIX,
    get_age_group,
)
from .models import (
    StoryRequest,
    ImageScene,
    CharacterBlueprint,
    ImageGeneration,
    StoryResponse,
)
from .prompts_story import build_enhanced_prompt

PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "399874538613")
LOCATION = os.environ.get("GCP_LOCATION", "us-west1")
TUNING_JOB_ID = os.environ.get("TUNING_JOB_ID", "9111291944687894528")


class StoryGenerator:
    def __init__(self):
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        self.model = None
        self._initialize_model()

    def _initialize_model(self):
        # 暂时直接用 base model 测试，跳过 tuned model
        # TODO: 修复 tuned model safety filter 问题后恢复
        self.model = GenerativeModel("gemini-2.0-flash-001")
        print("✅ Using base model: gemini-2.0-flash-001")

    def count_words(self, text: str, language: str) -> int:
        if language == "zh":
            return len(re.findall(r'[\u4e00-\u9fff]', text))
        return len(text.split())

    def validate_image_generation(self, img_gen: Dict, expected: int, gender: str) -> bool:
        try:
            assert "character_blueprint" in img_gen and "scenes" in img_gen
            bp = img_gen["character_blueprint"]
            for k in ["species", "appearance", "outfit", "age_appearance"]:
                assert k in bp, f"Missing {k}"
            scenes = img_gen["scenes"]
            if abs(len(scenes) - expected) > 1:
                return False
            return True
        except AssertionError:
            return False

    def create_fallback_image_generation(self, story: str, request: StoryRequest, num_scenes: int) -> Dict:
        sentences = [s.strip() for s in re.split(r'[。!?.]', story) if s.strip()]
        while len(sentences) < num_scenes:
            sentences.extend(sentences[: num_scenes - len(sentences)])
        step = len(sentences) / num_scenes
        selected = [sentences[int(i * step)] for i in range(num_scenes)]
        animal = request.animal_type or "small animal"
        gender = request.gender_preference
        is_human = "human" in animal.lower() or "kid" in animal.lower()
        char_type = "human" if is_human else "animal"
        markers = GENDER_VISUAL_MARKERS[gender][char_type]
        blueprint = {
            "species": animal,
            "appearance": markers["appearance"],
            "outfit": markers["outfit"],
            "age_appearance": "young",
            "personality_visual": request.character_type or "friendly",
            "gender_markers": {"primary": "", "secondary": "", "pronouns": markers["pronouns"].split(",")[0].strip()},
            "color_palette": {"hair": "", "eyes": "", "primary_outfit": "", "secondary_outfit": "", "accent_color": ""},
        }
        scenes = []
        for i in range(num_scenes):
            scenes.append({
                "frame": i + 1,
                "story_text": selected[i],
                "scene_content": {
                    "character_action": f"in scene {i+1}",
                    "character_expression": "appropriate",
                    "character_facing": "forward",
                    "location": "setting",
                    "environment": "surroundings",
                    "props": [],
                    "atmosphere": "mood",
                },
            })
        return {"character_blueprint": blueprint, "scenes": scenes}

    def generate_story(self, request: StoryRequest) -> StoryResponse:
        age_group = get_age_group(request.age)
        num_scenes = AGE_MATRIX[age_group]["num_scenes"]
        prompt = build_enhanced_prompt(request)
        print(f"📝 Prompt length: {len(prompt)} chars")
        story_data = self._try_structured_generation(prompt)
        if not story_data or "story" not in story_data:
            print("⚠️ Structured failed, trying text generation...")
            story_data = self._try_text_generation(prompt)
        title = story_data.get("title", "")
        story = story_data.get("story", "")
        summary = story_data.get("summary", "")
        image_gen = story_data.get("image_generation")
        if not story:
            print(f"❌ No story in response. story_data keys: {list(story_data.keys())}")
            print(f"❌ story_data preview: {str(story_data)[:500]}")
            raise RuntimeError("Story generation failed")
        if not title:
            title = f"The {request.animal_type or 'Character'}'s Story"[:50]
        if not summary:
            summary = " ".join(story.split()[:40]) + "..."
        if not image_gen or not self.validate_image_generation(image_gen, num_scenes, request.gender_preference):
            image_gen = self.create_fallback_image_generation(story, request, num_scenes)
        word_count = self.count_words(story, request.language)
        try:
            character_bp = CharacterBlueprint(**image_gen["character_blueprint"])
            scenes = [ImageScene(**s) for s in image_gen["scenes"]]
            img_gen_obj = ImageGeneration(character_blueprint=character_bp, scenes=scenes)
        except Exception:
            img_gen_obj = image_gen
        return StoryResponse(
            title=title,
            story=story,
            summary=summary,
            word_count=word_count,
            image_generation=img_gen_obj,
        )

    def _try_structured_generation(self, prompt: str) -> Dict:
        try:
            config = GenerationConfig(temperature=0.7, top_p=0.9, max_output_tokens=8192)
            response = self.model.generate_content(
                "Generate ONLY JSON, no markdown.\n\n" + prompt,
                generation_config=config,
                safety_settings=SAFETY_SETTINGS,
            )
            raw = getattr(response, "text", "")
            print(f"📥 Structured response ({len(raw)} chars): {raw[:300]}...")
            result = self._parse_json(raw)
            print(f"📋 Parsed keys: {list(result.keys()) if result else 'EMPTY'}")
            return result
        except Exception as e:
            print(f"❌ Structured generation error: {e}")
            traceback.print_exc()
            return {}

    def _try_text_generation(self, prompt: str) -> Dict:
        try:
            config = GenerationConfig(temperature=0.7, top_p=0.9, max_output_tokens=8192)
            response = self.model.generate_content(
                "JSON only:\n\n" + prompt,
                generation_config=config,
                safety_settings=SAFETY_SETTINGS,
            )
            raw = getattr(response, "text", "")
            print(f"📥 Text response ({len(raw)} chars): {raw[:300]}...")
            result = self._parse_json(raw)
            print(f"📋 Parsed keys: {list(result.keys()) if result else 'EMPTY'}")
            return result
        except Exception as e:
            print(f"❌ Text generation error: {e}")
            traceback.print_exc()
            return {}

    def _parse_json(self, text: str) -> Dict:
        s = text.strip()
        if s.startswith("```json"):
            s = s[7:]
        if s.startswith("```"):
            s = s[3:]
        if s.endswith("```"):
            s = s[:-3]
        s = s.strip()

        # Attempt 1: direct parse
        try:
            return json.loads(s)
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON parse attempt 1 failed: {e}")

        # Attempt 2: fix unescaped newlines inside strings
        try:
            fixed = re.sub(r'(?<=": ")(.*?)(?="[,\}])', 
                          lambda m: m.group(0).replace('\n', '\\n'), s, flags=re.DOTALL)
            return json.loads(fixed)
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON parse attempt 2 failed: {e}")

        # Attempt 3: truncated JSON - try to salvage by closing brackets
        try:
            # Find the last complete key-value pair
            for end_char in ['}]}}}', '}]}}', '}]}', '}}', '}']:
                test = s.rstrip(',') + end_char
                try:
                    result = json.loads(test)
                    print(f"✅ JSON salvaged with closing: {end_char}")
                    return result
                except json.JSONDecodeError:
                    continue
        except Exception:
            pass

        print(f"❌ JSON parse all attempts failed")
        print(f"   Raw text ({len(s)} chars): {s[:300]}...")
        return {}

    def response_to_dict(self, response: StoryResponse) -> Dict:
        data = {
            "title": response.title,
            "story": response.story,
            "summary": response.summary,
            "word_count": response.word_count,
        }
        if response.image_generation:
            if hasattr(response.image_generation, "character_blueprint"):
                data["image_generation"] = {
                    "character_blueprint": asdict(response.image_generation.character_blueprint),
                    "scenes": [asdict(s) for s in response.image_generation.scenes],
                }
            else:
                data["image_generation"] = response.image_generation
        return data