import json
import os
import urllib.request

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("Missing GEMINI_API_KEY")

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

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"
payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {"responseMimeType": "application/json"}
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode("utf-8"))

raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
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
