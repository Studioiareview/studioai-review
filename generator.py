import hashlib
import html
import io
import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFont

# Troque para False depois da próxima execução se não quiser regenerar imagens antigas
FORCE_REFRESH_IMAGES = True

with open("config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

with open("topics.txt", "r", encoding="utf-8") as f:
    TOPICS = [line.strip() for line in f if line.strip()]

published_file = "published.json"
if os.path.exists(published_file):
    with open(published_file, "r", encoding="utf-8") as f:
        PUBLISHED = json.load(f)
else:
    PUBLISHED = [
        {
            "title": "Best AI Virtual Staging Software for Real Estate Agents in 2026",
            "slug": "best-ai-virtual-staging-software-2026.html",
            "image": "virtual-staging-2026.png",
            "date": "Thu, 10 Dec 2026 14:00:00 GMT",
        },
        {
            "title": "How to Turn a SketchUp Model into a Photorealistic Render in 15 Seconds",
            "slug": "sketchup-to-photorealistic-render-ai-2026.html",
            "image": "sketchup-ai-render.png",
            "date": "Thu, 10 Dec 2026 14:15:00 GMT",
        },
        {
            "title": "AI HomeDesign vs Collov AI: Honest Virtual Staging Comparison (2026)",
            "slug": "ai-homedesign-vs-collov-ai-comparison.html",
            "image": "aihomedesign-vs-collov.png",
            "date": "Thu, 10 Dec 2026 14:30:00 GMT",
        },
    ]

# 30 curated high-resolution architectural & interior photography URLs (vertical 2:3 crop)
ARCHITECTURAL_BACKGROUNDS = [
    "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1615529182904-14819c35db37?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600121848594-d8644e57abab?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600573472591-ee6b68d14c68?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1617806118233-18e1de247200?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600607687644-c7171b42498f?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600210491892-03d54c0aaf87?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1616137466211-f939a420be84?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1618219908412-a29a1bb7b86e?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600585154526-990dced4db0d?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1616594039964-ae9021a400a0?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600607688969-a5bfcd646154?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1615873968403-89e068629265?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600566752355-35792bedcfea?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1616486029451-30641ec7438a?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600210491369-e753d80a41f3?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1618220179428-22790b461013?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600585152220-90363fe7e115?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1615529328331-f8917597711f?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1616593969747-4797d7669b13?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1600566753376-12c8ab7fb75b?w=1000&h=1500&fit=crop&q=85",
    "https://images.unsplash.com/photo-1615874959474-d609969a20ed?w=1000&h=1500&fit=crop&q=85",
]

published_titles = {item["title"] for item in PUBLISHED}
pending = [t for t in TOPICS if t not in published_titles]


def slugify(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text + ".html"


def xml_safe(text):
    return html.escape(str(text), quote=True)


def wrap_lines(title, max_chars=26):
    words = title.split()
    lines, cur = [], ""
    for word in words:
        if len(cur + " " + word) <= max_chars:
            cur = (cur + " " + word).strip()
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:4]


def fetch_background_photo(title, w, h, photo_index=None):
    total = len(ARCHITECTURAL_BACKGROUNDS)
    if photo_index is None:
        photo_index = int(hashlib.md5(title.encode("utf-8")).hexdigest(), 16) % total
    else:
        photo_index = photo_index % total

    # Tenta a foto selecionada e, se alguma URL falhar, avança para a próxima disponível
    for offset in range(total):
        url = ARCHITECTURAL_BACKGROUNDS[(photo_index + offset) % total]
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            photo = Image.open(io.BytesIO(data)).convert("RGB")
            return photo.resize((w, h), Image.Resampling.LANCZOS)
        except Exception:
            continue
    return None


def create_pin_image(filename, title, photo_index=None):
    w, h = 1000, 1500
    photo = fetch_background_photo(title, w, h, photo_index=photo_index)
    lines = wrap_lines(title, max_chars=25)

    if photo is not None:
        img = photo.convert("RGBA")
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Subtle top badge
        draw.rounded_rectangle([60, 60, 465, 118], radius=12, fill=(44, 62, 45, 235))
        draw.text((85, 76), "ARCHITECTURAL AI BENCHMARK", fill=(250, 249, 246, 255), font=ImageFont.load_default(size=22))

        # Editorial bottom card over photo
        card_height = 175 + len(lines) * 68
        card_top = h - card_height - 55
        draw.rounded_rectangle([55, card_top, w - 55, h - 55], radius=24, fill=(250, 249, 246, 245))
        draw.rectangle([55, card_top, w - 55, card_top + 14], fill=(44, 62, 45, 255))

        y = card_top + 48
        for line in lines:
            draw.text((95, y), line, fill=(30, 36, 30, 255), font=ImageFont.load_default(size=50))
            y += 66

        draw.text(
            (95, h - 115),
            "STUDIOAI REVIEW  •  2026 TESTED COMPARISON",
            fill=(44, 62, 45, 255),
            font=ImageFont.load_default(size=22),
        )

        img = Image.alpha_composite(img, overlay).convert("RGB")
    else:
        img = Image.new("RGB", (w, h), "#FAF9F6")
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, w, 24], fill="#2C3E2D")
        draw.rectangle([70, 90, w - 70, h - 90], fill="#F2EFE9", outline="#D6CFC2", width=3)
        draw.rectangle([110, 140, 440, 195], fill="#2C3E2D")
        draw.text((130, 154), "ARCHITECTURAL AI GUIDE", fill="#FAF9F6", font=ImageFont.load_default(size=22))
        y = 260
        for line in lines:
            draw.text((110, y), line, fill="#1E241E", font=ImageFont.load_default(size=52))
            y += 70
        draw.rectangle([110, h - 260, w - 110, h - 160], fill="#2C3E2D")
        draw.text((145, h - 225), "STUDIOAI REVIEW  •  2026 VERIFIED BENCHMARK", fill="#FAF9F6", font=ImageFont.load_default(size=24))

    os.makedirs("images", exist_ok=True)
    img.save(f"images/{filename}", "PNG")


def build_technical_analysis(topic):
    t = topic.lower()
    if "sketchup" in t or "render" in t or "3d" in t or "architect" in t:
        return """
        <h2>Architectural Geometry &amp; Rendering Analysis</h2>
        <p>For practicing architects and interior designers exporting viewport captures from SketchUp, Revit, or Archicad, line-weight preservation is the primary benchmark. Generic diffusion models frequently warp window mullions, ceiling coffers, and custom millwork proportions.</p>
        <p>Dedicated structural rendering workflows like <strong>PromeAI</strong> lock edge geometry first before calculating global illumination and material roughness—turning clay massing models into client-ready presentation boards in seconds rather than hours of traditional ray-tracing setup.</p>
        """
    if " vs " in t or "comparison" in t:
        return """
        <h2>Head-to-Head Benchmark Criteria</h2>
        <p>In direct side-by-side testing across identical vacant living rooms, primary bedrooms, and open-concept kitchens, we evaluated each platform on four strict criteria: true-to-scale furniture dimensions, natural window shadow consistency, floor reflection accuracy, and turnaround cost per listing.</p>
        <p>While <strong>AI HomeDesign</strong> leads in MLS-compliant structural preservation and fast single-click staging, <strong>Collov AI</strong> offers strong multi-angle style variations for design mood boards, and <strong>PromeAI</strong> remains unmatched when working from CAD or 3D linework.</p>
        """
    return """
    <h2>Real Estate Virtual Staging &amp; MLS Compliance Analysis</h2>
    <p>When staging vacant residential listings for MLS and Zillow marketing, maintaining unaltered walls, flooring textures, baseboards, and window views is non-negotiable. Over-edited renders that change architectural finishes risk buyer distrust and listing compliance issues.</p>
    <p>Specialized virtual staging engines isolate floor planes and natural light sources before placing contemporary furniture groupings—delivering realistic shadow falloff and accurate human-scale proportions at a fraction of physical staging costs.</p>
    """


def upgrade_legacy_images():
    os.makedirs("images", exist_ok=True)
    total_items = len(PUBLISHED)
    for idx, item in enumerate(PUBLISHED):
        img_path = os.path.join("images", item["image"])
        # Atribui um índice único sequencial (do mais antigo ao mais novo) para nunca repetir fotos
        unique_photo_idx = total_items - 1 - idx
        if FORCE_REFRESH_IMAGES or not os.path.exists(img_path) or os.path.getsize(img_path) < 250_000:
            create_pin_image(item["image"], item["title"], photo_index=unique_photo_idx)


def rebuild_feeds():
    base_url = CONFIG["site_url"].rstrip("/")
    safe_site_title = xml_safe(CONFIG.get("site_title", "StudioAI Review"))
    rss_items = ""
    sitemap_urls = f"  <url><loc>{xml_safe(base_url)}/</loc><priority>1.0</priority></url>\n"

    for item in PUBLISHED:
        safe_title = xml_safe(item["title"])
        safe_link = xml_safe(f"{base_url}/articles/{item['slug']}")
        safe_img = xml_safe(f"{base_url}/images/{item['image']}")
        safe_date = xml_safe(item["date"])

        rss_items += f"""  <item>
    <title>{safe_title}</title>
    <link>{safe_link}</link>
    <guid>{safe_link}</guid>
    <pubDate>{safe_date}</pubDate>
    <description>Architect-tested comparison and workflow guide: {safe_title}</description>
    <enclosure url="{safe_img}" type="image/png" />
  </item>\n"""
        sitemap_urls += f"  <url><loc>{safe_link}</loc><priority>0.9</priority></url>\n"

    with open("rss.xml", "w", encoding="utf-8") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">
<channel>
  <title>{safe_site_title}</title>
  <link>{xml_safe(base_url)}/</link>
  <description>Architect-tested comparisons of AI virtual staging, SketchUp rendering, and interior design software.</description>
  <language>en-us</language>
{rss_items}</channel>
</rss>""")

    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{sitemap_urls}</urlset>""")


new_article_slug = None

if pending:
    topic = pending[0]
    new_article_slug = slugify(topic)
    img_name = new_article_slug.replace(".html", ".png")
    # Usa o próximo índice sequencial baseado na quantidade de artigos já publicados
    create_pin_image(img_name, topic, photo_index=len(PUBLISHED))
    safe_topic_html = html.escape(topic)
    analysis_section = build_technical_analysis(topic)

    tools_rows = ""
    for t in CONFIG["tools"]:
        tools_rows += f"""
        <tr>
          <td><strong>{html.escape(t['name'])}</strong><br><small>Rating: {html.escape(str(t['rating']))}</small></td>
          <td>{html.escape(t['tagline'])}</td>
          <td>{html.escape(t['price'])}</td>
          <td><a href="{html.escape(t['affiliate_url'], quote=True)}" target="_blank" rel="nofollow sponsored noopener" class="btn">Try {html.escape(t['name'])} →</a></td>
        </tr>"""

    article_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" type="image/jpeg" href="/images/logo.jpeg.jpeg" />
  <meta property="og:image" content="https://studioai-review.altum.workers.dev/images/logo.jpeg.jpeg" />
  <title>{safe_topic_html} — StudioAI Review</title>
  <meta name="description" content="Architectural and real estate benchmark: {safe_topic_html}. Compare AI HomeDesign, Collov AI, and PromeAI." />
  <style>
    body {{ background:#FAF9F6; color:#1E241E; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; line-height:1.65; margin:0; }}
    header {{ border-bottom:1px solid #DCD6CA; padding:1.25rem 5%; display:flex; justify-content:space-between; align-items:center; background:#FAF9F6; }}
    .logo {{ font-family:Georgia,serif; font-size:1.45rem; font-weight:700; color:#2C3E2D; text-decoration:none; display:flex; align-items:center; gap:10px; }}
    .nav-back {{ color:#2C3E2D; text-decoration:none; font-weight:500; }}
    .container {{ max-width:920px; margin:0 auto; padding:2.5rem 1.5rem; }}
    h1,h2 {{ font-family:Georgia,serif; }}
    table {{ width:100%; border-collapse:collapse; margin:2rem 0; background:#fff; border:1px solid #DCD6CA; }}
    th {{ background:#2C3E2D; color:#fff; padding:0.9rem; text-align:left; }}
    td {{ padding:0.9rem; border-bottom:1px solid #DCD6CA; }}
    .btn {{ display:inline-block; background:#2C3E2D; color:#fff; padding:0.6rem 1.1rem; border-radius:6px; text-decoration:none; font-weight:600; }}
  </style>
</head>
<body>
  <header>
    <a href="/" class="logo">
      <img src="/images/logo.jpeg.jpeg" alt="StudioAI Review" style="height:36px;width:36px;border-radius:6px;object-fit:cover;" />
      <span>StudioAI Review</span>
    </a>
    <a href="/" class="nav-back">← All Reviews</a>
  </header>
  <main class="container">
    <h1>{safe_topic_html}</h1>
    <p>Evaluating architectural scale accuracy, natural lighting behavior, and workflow speed across top AI platforms used by US architects, interior designers, and real estate agents.</p>
    <table>
      <thead><tr><th>Tool</th><th>Best Use Case</th><th>Price</th><th>Access</th></tr></thead>
      <tbody>{tools_rows}</tbody>
    </table>
    {analysis_section}
  </main>
</body>
</html>"""
    os.makedirs("articles", exist_ok=True)
    with open(f"articles/{new_article_slug}", "w", encoding="utf-8") as f:
        f.write(article_html)

    now_rfc = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    PUBLISHED.insert(0, {"title": topic, "slug": new_article_slug, "image": img_name, "date": now_rfc})
    with open(published_file, "w", encoding="utf-8") as f:
        json.dump(PUBLISHED, f, indent=2)

upgrade_legacy_images()
rebuild_feeds()

if new_article_slug:
    base_url = CONFIG["site_url"].rstrip("/")
    indexnow_payload = json.dumps({
        "host": "studioai-review.altum.workers.dev",
        "key": "11818db792934c0cb2ecebd550adffff",
        "keyLocation": f"{base_url}/11818db792934c0cb2ecebd550adffff.txt",
        "urlList": [
            f"{base_url}/articles/{new_article_slug}",
            f"{base_url}/",
        ],
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=indexnow_payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            print(f"IndexNow ping enviado com sucesso: HTTP {res.status}")
    except Exception as e:
        print(f"Aviso IndexNow: {e}")
