import json
import os

OUTPUT_DIR = "dist"
BASE_URL = "https://auto-calc-engine.pages.dev"

os.makedirs(OUTPUT_DIR, exist_ok=True)

with open("niches.json", "r", encoding="utf-8-sig") as f:
    niches = json.load(f)

with open("template.html", "r", encoding="utf-8-sig") as f:
    base_template = f.read()

index_links = []
sitemap_urls = [f"<url><loc>{BASE_URL}/index.html</loc></url>"]

for item in niches:
    inputs_html = ""
    js_extract = ""
    for inp in item["inputs"]:
        inputs_html += f"""
        <div class="input-group">
          <label for="{inp['id']}">{inp['label']}</label>
          <input type="number" id="{inp['id']}" value="{inp['default']}" step="any" />
        </div>"""
        js_extract += f"const {inp['id']} = parseFloat(document.getElementById('{inp['id']}').value) || 0;\n      "

    page = base_template
    page = page.replace("{{TITLE}}", item["title"])
    page = page.replace("{{CATEGORY}}", item["category"])
    page = page.replace("{{DESCRIPTION}}", item["description"])
    page = page.replace("{{INPUTS_HTML}}", inputs_html)
    page = page.replace("{{JS_EXTRACT_INPUTS}}", js_extract)
    page = page.replace("{{FORMULA_JS}}", item["formula_js"])
    page = page.replace("{{UPSELL_TITLE}}", item["upsell_title"])
    page = page.replace("{{UPSELL_DESC}}", item["upsell_desc"])
    page = page.replace("{{UPSELL_PRICE}}", item["upsell_price"])

    filename = f"{item['slug']}.html"
    with open(os.path.join(OUTPUT_DIR, filename), "w", encoding="utf-8") as out_f:
        out_f.write(page)

    index_links.append(
        f'<a href="{filename}" style="display:block;padding:18px;margin-bottom:12px;background:#121216;border:1px solid #27272a;border-radius:12px;color:#fafafa;text-decoration:none;">'
        f'<span style="font-size:12px;color:#10b981;font-weight:600;">{item["category"]}</span>'
        f'<div style="font-size:18px;font-weight:600;margin-top:4px;">{item["title"]}</div>'
        f'<div style="font-size:14px;color:#a1a1aa;margin-top:4px;">{item["description"]}</div></a>'
    )
    sitemap_urls.append(f"<url><loc>{BASE_URL}/{filename}</loc></url>")

index_html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Free US Business & Finance Calculators</title></head><meta name="google-site-verification" ... />
<body style="background:#09090b;color:#fafafa;font-family:sans-serif;max-width:720px;margin:0 auto;padding:40px 16px;">
<h1 style="font-size:32px;margin-bottom:8px;">Business & Unit Economics Calculators</h1>
<p style="color:#a1a1aa;margin-bottom:32px;">Free, instant financial tools for e-commerce founders, SaaS operators, and consultants.</p>
{''.join(index_links)}
</body></html>"""

with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(index_html)

sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{''.join(sitemap_urls)}
</urlset>"""

with open(os.path.join(OUTPUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap_xml)

print(f"Success! Generated {len(niches)} calculator pages in /{OUTPUT_DIR}")
with open(os.path.join(OUTPUT_DIR, "google0cce7b0a63d30c5f.html"), "w", encoding="utf-8") as f:
    f.write("google-site-verification: google0cce7b0a63d30c5f.html")
