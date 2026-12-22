"""Bundle the Villa Mul HaHar site into one self-contained HTML file: dist/villa-mul-hahar.html
Run:  python3 build-single.py"""
import base64, json, pathlib, re

d = pathlib.Path(__file__).parent
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
html = (d / "index.html").read_text()

css = re.sub(r"url\(\.\./fonts/([^)]+)\)",
             lambda m: "url(data:font/woff2;base64," + b64(d / "fonts" / m.group(1)) + ")",
             (d / "css/style.css").read_text())
html = re.sub(r'<link rel="stylesheet" href="css/style\.css(\?v=[\w-]+)?">', lambda m: "<style>\n" + css + "\n</style>", html)
html = re.sub(r'\s*<meta property="og:image"[^>]*>', "", html)

photos = {p.stem: "data:image/jpeg;base64," + b64(p) for p in sorted((d / "img/photos").glob("*.jpg"))}
main = (d / "js/main.js").read_text()
old = "const photo = (k) => `img/photos/${k}.jpg`;"
assert old in main
main = main.replace(old, "const photo = (k) => window.__PHOTOS[k];")
hero = re.search(r"const heroPhoto = .*\n", main).group(0)
main = main.replace(hero, "const heroPhoto = photo; // the single file keeps the smaller photos\n")
html = re.sub(r'src="img/photos/([\w-]+)\.jpg"', r'data-src-photo="\1"', html)
html = re.sub(r'url\(img/photos/([\w-]+)\.jpg\)', r'url()" data-bg-photo="\1', html)
fill = ("document.querySelectorAll('[data-src-photo]').forEach(function(e){e.src=__PHOTOS[e.dataset.srcPhoto]});"
        "document.querySelectorAll('[data-bg-photo]').forEach(function(e){e.style.backgroundImage='url('+__PHOTOS[e.dataset.bgPhoto]+')'});")
html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n<script>window.__PHOTOS=" + json.dumps(photos) + ";</script>", html, count=1)
html = re.sub(r'<script src="js/main\.js(\?v=[\w-]+)?"></script>', lambda m: "<script>\n" + fill + "\n" + main.replace("</script", "<\\/script") + "\n</script>", html)
html = re.sub(r'(src|href)="img/(logo[\w-]*)\.jpg"', lambda m: m.group(1) + '="data:image/jpeg;base64,' + b64(d / "img" / (m.group(2) + ".jpg")) + '"', html)
html = re.sub(r'<link rel="preload" as="image"[^>]*>\s*', '', html)
html = re.sub(r'<link rel="icon"[^>]*>', '', html)
for leftover in ("img/logo","img/photos/", 'href="css', 'src="js', "../fonts"):
    assert leftover not in html, leftover
out = d / "dist" / "villa-mul-hahar.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html)
print(out, round(out.stat().st_size / 1e6, 1), "MB")
