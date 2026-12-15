import json
import os
import urllib.error
import urllib.request

API_KEY = (os.environ.get("GEMINI_API_KEY") or "").strip()
if not API_KEY:
    raise ValueError("GEMINI_API_KEY secret is empty! Check Settings -> Secrets and variables -> Actions.")

with open("niches.json", "r", encoding="utf-8-sig") as f:
    existing = json.load(f)

existing_slugs = [item["slug"] for item in existing]

prompt = f"""
You are a senior US business finance engineer. Generate 2 brand-new, high-intent B2B or e-commerce calculator definitions in valid JSON array format.
Do NOT duplicate any of these existing slugs: {json.dumps(existing_slugs)}

Return ONLY a raw JSON array (no markdown fences, no commentary) matching this exact schema:
[
  {{
    "slug": "kebab-case-url-slug",
    "title": "US-Targeted Calculator Title (USD)",
    "category": "Short Category Name",
    "description": "Clear 1-sentence SEO description.",
    "inputs": [
      {{ "id": "valid_js_var_name", "label": "Input Label ($ or %)", "default": 100 }}
    ],
    "formula_js": "Valid JS body using input ids as variables, returning {{ primaryLabel: '...', primaryValue: '...', secondaryLabel: '...', secondaryValue: '...' }};",
    "upsell_title": "Companion Excel & Notion Template Title",
    "upsell_desc": "1-sentence benefit for US small business owners.",
    "upsell_price": "$15"
  }}
]
"""

payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {"responseMimeType": "application/json"}
}

raw_text = None
last_error = ""

for model in ["gemini-2.5-flash", "gemini-2.5-flash-lite"]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={API_KEY}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
            print(f"Successfully generated using {model}")
            break
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        last_error = f"{model} failed with HTTP {e.code}: {err_body}"
        print(last_error)

if not raw_text:
    raise RuntimeError(f"All Gemini models failed. Details -> {last_error}")

new_items = json.loads(raw_text)

added = 0
for item in new_items:
    if item.get("slug") and item["slug"] not in existing_slugs:
        existing.append(item)
        existing_slugs.append(item["slug"])
        added += 1

with open("niches.json", "w", encoding="utf-8") as f:
    json.dump(existing, f, indent=2)

print(f"Added {added} new calculators. Total calculators: {len(existing)}")
