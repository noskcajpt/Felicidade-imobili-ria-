from pathlib import Path
from html.parser import HTMLParser
import re
from PIL import Image, ImageOps

ROOT = Path(".")
converted = 0

# Create optimized WebP siblings while keeping every original image as fallback.
for path in ROOT.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in {".jpg", ".jpeg"}:
        continue
    if ".git" in path.parts or " .github" in path.parts:
        continue
    target = path.with_suffix(".webp")
    try:
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
            image.save(target, "WEBP", quality=82, method=6)
        converted += 1
    except Exception as exc:
        print(f"SKIP {path}: {exc}")

# Prefer WebP in browsers that support it; retain the original JPG fallback.
img_pattern = re.compile(r'<img\b[^>]*>', re.IGNORECASE)
src_pattern = re.compile(r'\bsrc=(["\'])([^"\']+\.(?:jpg|jpeg))(?:\?[^"\']*)?\1', re.IGNORECASE)

updated = 0
for html in ROOT.rglob("*.html"):
    original = html.read_text(encoding="utf-8")
    if "<picture" in original.lower():
        continue
    def wrap(match):
        tag = match.group(0)
        src_match = src_pattern.search(tag)
        if not src_match:
            return tag
        src = src_match.group(2)
        if src.startswith(("http://", "https://", "data:")):
            return tag
        webp = re.sub(r'\.(?:jpg|jpeg)$', '.webp', src, flags=re.IGNORECASE)
        return f'<picture><source srcset="{webp}" type="image/webp">{tag}</picture>'
    revised = img_pattern.sub(wrap, original)
    if revised != original:
        html.write_text(revised, encoding="utf-8")
        updated += 1

print(f"WebP criados: {converted}; páginas HTML com fallback: {updated}")
