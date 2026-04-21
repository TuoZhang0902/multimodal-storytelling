import os
import json
import time
import copy
from pathlib import Path
from typing import List, Dict, Any, Optional
import requests

COMFY_HOST = os.environ.get("COMFY_HOST", "http://127.0.0.1:8188")


def _find_workflow_template() -> Dict[str, Any]:
    project_root = Path(__file__).resolve().parents[1]
    common_names = ["flux_app_api.json", "Flux app api.json", "workflow_api.json", "comfyui_workflow.json"]
    search_dirs = [project_root / "workflows", project_root]
    for folder in search_dirs:
        for name in common_names:
            path = folder / name
            if path.exists():
                try:
                    with path.open("r", encoding="utf-8") as f:
                        data = json.load(f)
                    prompt = data.get("prompt", data)
                    if isinstance(prompt, dict):
                        return prompt
                except Exception:
                    pass
    raise FileNotFoundError("ComfyUI workflow template not found!")


def _detect_positive_clip_node(workflow: Dict) -> Optional[str]:
    if "9" in workflow and workflow["9"].get("class_type") == "CLIPTextEncode":
        return "9"
    for node_id, node in workflow.items():
        if isinstance(node, dict):
            ct = node.get("class_type", "").lower()
            if "cliptextencode" in ct:
                title = str(node.get("_meta", {}).get("title", "")).lower()
                if "negative" not in title:
                    return node_id
    return None


def _detect_negative_clip_node(workflow: Dict) -> Optional[str]:
    for node_id, node in workflow.items():
        if isinstance(node, dict):
            title = str(node.get("_meta", {}).get("title", "")).lower()
            ct = node.get("class_type", "").lower()
            if "clip" in ct and "text" in ct and "negative" in title:
                return node_id
    return None


def _detect_lora_loader_node(workflow: Dict) -> Optional[str]:
    if "4" in workflow and workflow["4"].get("class_type") == "LoraLoader":
        return "4"
    for node_id, node in workflow.items():
        if isinstance(node, dict):
            ct = node.get("class_type", "").lower()
            if "lora" in ct and "loader" in ct:
                return node_id
    return None


def _patch_workflow(
    workflow: Dict,
    positive_node_id: str,
    positive_text: str,
    negative_node_id: Optional[str],
    negative_text: str,
    lora_node_id: Optional[str],
    lora_config: Optional[Dict],
    seed: int,
    filename_prefix: str,
) -> Dict:
    wf = copy.deepcopy(workflow)
    if positive_node_id in wf:
        wf[positive_node_id].setdefault("inputs", {})["text"] = positive_text
    if negative_node_id and negative_node_id in wf:
        wf[negative_node_id].setdefault("inputs", {})["text"] = negative_text
    if lora_node_id and lora_node_id in wf and lora_config:
        wf[lora_node_id]["inputs"]["lora_name"] = lora_config["lora_name"]
        wf[lora_node_id]["inputs"]["strength_model"] = lora_config["lora_strength"]
        wf[lora_node_id]["inputs"]["strength_clip"] = lora_config["lora_strength"]
    for node in wf.values():
        if isinstance(node, dict):
            inputs = node.get("inputs", {})
            if "seed" in inputs:
                inputs["seed"] = seed
            if "noise_seed" in inputs:
                inputs["noise_seed"] = seed
    has_save = any(isinstance(n, dict) and n.get("class_type") == "SaveImage" for n in wf.values())
    if not has_save:
        max_id = max([int(k) for k in wf.keys() if str(k).isdigit()] + [0])
        wf[str(max_id + 1)] = {
            "class_type": "SaveImage",
            "inputs": {"images": ["7", 0], "filename_prefix": filename_prefix},
        }
    return wf


def _queue_prompt(workflow: Dict, client_id: str) -> str:
    url = f"{COMFY_HOST}/prompt"
    response = requests.post(url, json={"prompt": workflow, "client_id": client_id}, timeout=60)
    response.raise_for_status()
    prompt_id = response.json().get("prompt_id")
    if not prompt_id:
        raise RuntimeError(str(response.json()))
    return prompt_id


def _wait_for_completion(prompt_id: str, timeout: int = 300) -> List[str]:
    url = f"{COMFY_HOST}/history/{prompt_id}"
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(url, timeout=10)
            if r.status_code != 200:
                time.sleep(1)
                continue
            entry = r.json().get(prompt_id, {})
            if entry.get("status", {}).get("status_str") in ["error", "failed"]:
                raise RuntimeError(str(entry.get("status")))
            image_paths = []
            for node_output in entry.get("outputs", {}).values():
                if isinstance(node_output, dict):
                    for img in node_output.get("images", []):
                        if img.get("type") == "output":
                            filename = img.get("filename")
                            subfolder = img.get("subfolder", "")
                            if filename:
                                path = os.path.join("output", subfolder, filename) if subfolder else os.path.join("output", filename)
                                image_paths.append(path)
            if image_paths:
                return image_paths
        except requests.RequestException:
            pass
        time.sleep(1)
    raise TimeoutError(prompt_id)
