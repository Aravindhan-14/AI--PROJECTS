from flask import Flask, render_template, request
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load BLIP model (once)
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

@app.route("/", methods=["GET", "POST"])
def index():
    caption = None

    if request.method == "POST":
        file = request.files["image"]
        image_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(image_path)

        image = Image.open(image_path).convert("RGB")

        inputs = processor(image, return_tensors="pt")
        output = model.generate(**inputs)

        caption = processor.decode(output[0], skip_special_tokens=True)

    return render_template("index.html", caption=caption)

if __name__ == "__main__":
    app.run(debug=True)
