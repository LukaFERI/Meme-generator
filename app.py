from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont
import os, uuid

app = Flask(__name__)
UPLOAD = "static/uploads"
MEMES = "static/memes"
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp"}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])

def generate():
    file = request.files.get("image")
    top = request.form.get("top_text", "").upper()
    bottom = request.form.get("bottom_text", "").upper()

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED:
        return "Nepodprta vrsta datoteke", 400

    name = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(UPLOAD, name)
    file.save(path)

    out_name = f"{uuid.uuid4().hex}.png"
    make_meme(path, top, bottom, os.path.join(MEMES, out_name))
    return render_template("result.html", meme=f"memes/{out_name}")

def wrap_text(draw, text, font, max_width):
    words, lines, line = text.split(), [], ""
    for w in words:
        test = f"{line} {w}".strip()
        if draw.textlength(test, font=font) <= max_width:
            line = test
        else:
            lines.append(line)
            line = w
    lines.append(line)
    return lines

def draw_text(draw, text, font, img_w, y, anchor_bottom=False):
    lines = wrap_text(draw, text, font, img_w * 0.95)
    line_h = font.size + 4
    if anchor_bottom:
        y -= line_h * len(lines)
    for line in lines:
        x = (img_w - draw.textlength(line, font=font)) / 2   # centriranje
        draw.text((x, y), line, font=font, fill="white",
                  stroke_width=max(2, font.size // 15), stroke_fill="black")
        y += line_h

def make_meme(src, top, bottom, dst):
    img = Image.open(src).convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("Impact.ttf", h // 10)

    draw_text(draw, top, font, w, 10)
    draw_text(draw, bottom, font, w, h - 10, anchor_bottom=True)
    img.save(dst)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)