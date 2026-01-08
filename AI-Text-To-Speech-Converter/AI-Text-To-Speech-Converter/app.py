from flask import Flask, render_template, request, jsonify
from gtts import gTTS
import os
import uuid

app = Flask(__name__)

AUDIO_FOLDER = "static"
os.makedirs(AUDIO_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/text-to-speech", methods=["POST"])
def text_to_speech():
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided"}), 400

    filename = f"output_{uuid.uuid4().hex}.mp3"
    output_path = os.path.join(AUDIO_FOLDER, filename)

    tts = gTTS(text=text, lang="en")
    tts.save(output_path)

    return jsonify({
        "audio": f"/static/{filename}"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
