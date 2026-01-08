from flask import Flask, render_template, request, jsonify
from moviepy.editor import ImageClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont
import os
import textwrap

app = Flask(__name__)

IMAGE_DIR = "static/images"
VIDEO_PATH = "static/output.mp4"

os.makedirs(IMAGE_DIR, exist_ok=True)

def create_image(text, index):
    img = Image.new("RGB", (1280, 720), color=(30, 41, 59))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 48)
    except:
        font = ImageFont.load_default()

    wrapped = textwrap.fill(text, width=30)

    draw.multiline_text(
        (640, 360),
        wrapped,
        fill=(255, 255, 255),
        font=font,
        anchor="mm",
        align="center"
    )

    path = os.path.join(IMAGE_DIR, f"slide_{index}.png")
    img.save(path)
    return path

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate-video", methods=["POST"])
def generate_video():
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "Text is empty"}), 400

    # clear old images
    for f in os.listdir(IMAGE_DIR):
        os.remove(os.path.join(IMAGE_DIR, f))

    sentences = [s.strip() for s in text.split(".") if s.strip()]
    clips = []

    for i, line in enumerate(sentences):
        img_path = create_image(line, i)
        clip = ImageClip(img_path).set_duration(2)
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")
    video.write_videofile(VIDEO_PATH, fps=24)

    return jsonify({"video": "/static/output.mp4"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
