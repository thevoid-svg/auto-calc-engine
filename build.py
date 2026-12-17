import json
import os

BASE_URL = "https://auto-calc-engine.pages.dev"
OUTPUT_DIR = "dist"
os.makedirs(OUTPUT_DIR, exist_ok=True)

with open("niches.json", "r", encoding="utf-8-sig") as f:
    niches = json.load(f)

with open("template.html", "r", encoding="utf-8") as f:
    template = f.read()

index_links = []
sitemap_urls = [f"<url><loc>{BASE_URL}/</loc></url>"]

for item in niches:
    slug = item["slug"]
    filename = f"{slug}.html"

    inputs_html = ""
    for inp in item["inputs"]:
        inputs_html += f"""
        <div class="field">
          <label for="{inp['id']}">{inp['label']}</label>
          <input type="number" id="{inp['id']}" value="{inp['default']}" step="any" oninput="calculate()">
        </div>"""

    calc_lines = [f"const {inp['id']} = parseFloat(document.getElementById('{inp['id']}').value) || 0;" for inp in item["inputs"]]
    calc_lines.append(item["formula_js"])
    calc_body = "\n      ".join(calc_lines)

    page = (
        template
        .replace("{{TITLE}}", item["title"])
        .replace("{{CATEGORY}}", item["category"])
        .replace("{{DESCRIPTION}}", item["description"])
        .replace("{{INPUTS_HTML}}", inputs_html)
        .replace("{{CALC_BODY}}", calc_body)
        .replace("{{UPSELL_TITLE}}", item["upsell_title"])
        .replace("{{UPSELL_DESC}}", item["upsell_desc"])
        .replace("{{UPSELL_PRICE}}", item["upsell_price"])
    )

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
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Free US Business & Finance Calculators</title>
<meta name="google-site-verification" content="-uB63d083Edg6LYd8hQ7i_x4EptekHE6yhPCiweavLs" />
</head>
<body style="background:#09090b;color:#fafafa;font-family:sans-serif;max-width:720px;margin:0 auto;padding:40px 16px;">
<h1 style="font-size:32px;margin-bottom:8px;">Business & Unit Economics Calculators</h1>
<p style="color:#a1a1aa;margin-bottom:32px;">Free, instant financial tools for e-commerce founders, SaaS operators, and consultants.</p>
{''.join(index_links)}
</body>
</html>"""

with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(index_html)

sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{''.join(sitemap_urls)}
</urlset>"""

with open(os.path.join(OUTPUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap_xml)

print(f"Built {len(niches)} calculator pages + index.html + sitemap.xml")
