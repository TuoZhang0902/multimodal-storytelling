#!/usr/bin/env bash
# Test story-only flow (no ComfyUI). Requires API + Story Worker running with GCP auth.
set -e
API="${API_URL:-http://localhost:8000}"
echo "POST $API/storybook/generate (skip_images=true)"
curl -s -X POST "$API/storybook/generate" \
  -H "Content-Type: application/json" \
  -d '{"age":5,"language":"en","animal_type":"little white rabbit","character_type":"brave explorer","story_type":"adventure_fantasy","skip_images":true}' \
  | jq .
