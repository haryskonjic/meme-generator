"""Meme Generator - Flask + Pillow.

Tok obrade:
  1. korisnik u HTML formi bira sliku i upisuje gornji / donji tekst
  2. Flask primi fajl (POST /generate)
  3. Pillow otvori sliku, smanji je, nacrta tekst (bijelo sa crnim rubom)
  4. gotova slika se vrati u browser (base64 u istoj stranici)
"""
import base64
import io
import os

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp", "bmp"}
MAX_IMAGE_WIDTH = 900  # veće slike se smanjuju radi brzine

# Fontovi po prioritetu: Anton (u projektu) -> Impact (Windows) -> DejaVu (Docker/Linux)
FONT_CANDIDATES = [
    os.path.join(BASE_DIR, "fonts", "Anton-Regular.ttf"),
    "impact.ttf",
    "Impact.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "arialbd.ttf",
]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # max 10 MB upload


def load_font(size):
    """Vrati prvi font koji postoji; ako nijedan, Pillow-ov ugrađeni."""
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def wrap_text(draw, text, font, max_width):
    """Razbije tekst u redove tako da svaki stane u max_width."""
    lines, current = [], ""
    for word in text.split():
        test = f"{current} {word}".strip()
        if draw.textlength(test, font=font) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_text(draw, text, img_w, img_h):
    """Nađi najveći font u kojem tekst stane (max ~30% visine slike)."""
    max_width = img_w * 0.94
    size = max(img_w // 8, 24)
    while size > 14:
        font = load_font(size)
        lines = wrap_text(draw, text, font, max_width)
        line_h = size * 1.1
        fits_width = all(draw.textlength(l, font=font) <= max_width for l in lines)
        if fits_width and len(lines) * line_h <= img_h * 0.30:
            return font, lines, line_h
        size -= 2
    font = load_font(14)
    return font, wrap_text(draw, text, font, max_width), 16


def draw_meme_text(draw, text, img_w, img_h, position):
    text = text.strip().upper()
    if not text:
        return
    font, lines, line_h = fit_text(draw, text, img_w, img_h)
    stroke = max(font.size // 12, 2)
    margin = img_h * 0.02
    total_h = len(lines) * line_h
    y = margin if position == "top" else img_h - margin - total_h
    for line in lines:
        draw.text(
            (img_w / 2, y), line, font=font, fill="white",
            stroke_width=stroke, stroke_fill="black", anchor="ma",
        )
        y += line_h


def make_meme(file_stream, top_text, bottom_text):
    """Glavna funkcija: slika + tekst -> PNG bajtovi."""
    img = Image.open(file_stream)
    img = ImageOps.exif_transpose(img)  # ispravi rotaciju sa mobitela
    img = img.convert("RGB")

    if img.width > MAX_IMAGE_WIDTH:
        new_h = int(img.height * MAX_IMAGE_WIDTH / img.width)
        img = img.resize((MAX_IMAGE_WIDTH, new_h), Image.LANCZOS)

    draw = ImageDraw.Draw(img)
    draw_meme_text(draw, top_text, img.width, img.height, "top")
    draw_meme_text(draw, bottom_text, img.width, img.height, "bottom")

    out = io.BytesIO()
    img.save(out, format="PNG")
    return out.getvalue()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", meme=None, error=None, top="", bottom="")


@app.route("/generate", methods=["POST"])
def generate():
    top = request.form.get("top_text", "")[:200]
    bottom = request.form.get("bottom_text", "")[:200]
    file = request.files.get("image")

    def fail(msg):
        return render_template("index.html", meme=None, error=msg, top=top, bottom=bottom), 400

    if file is None or file.filename == "":
        return fail("Odaberi sliku prije generisanja.")
    if not allowed_file(file.filename):
        return fail("Nepodržan format. Koristi PNG, JPG, GIF, WEBP ili BMP.")

    try:
        png_bytes = make_meme(file.stream, top, bottom)
    except (UnidentifiedImageError, OSError):
        return fail("Ovaj fajl nije ispravna slika.")

    meme_b64 = base64.b64encode(png_bytes).decode("ascii")
    return render_template("index.html", meme=meme_b64, error=None, top=top, bottom=bottom)


@app.errorhandler(413)
def too_large(_e):
    return render_template(
        "index.html", meme=None, error="Slika je prevelika (max 10 MB).", top="", bottom=""
    ), 413


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    # host 0.0.0.0 je OBAVEZAN u Dockeru, inače se aplikaciji ne može pristupiti izvana
    app.run(host="0.0.0.0", port=port)
