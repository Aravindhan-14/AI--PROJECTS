from flask import Flask, request, render_template, send_file
import whisper, os, subprocess, uuid

# 🔥 Force ffmpeg path (Windows safety)
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\ffmpeg-8.0.1-essentials_build\bin"

app = Flask(__name__)

UPLOAD = "uploads"
OUTPUT = "outputs"
os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

# 🔥 BEST QUALITY MODEL (Tamil + Noise)
model = whisper.load_model("large")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/transcribe", methods=["POST"])
def transcribe():
    file = request.files["audio"]
    lang = request.form.get("language", "ta")
    uid = str(uuid.uuid4())

    src_path = os.path.join(UPLOAD, uid + "_" + file.filename)
    clean_wav = os.path.join(UPLOAD, uid + "_clean.wav")
    out_txt = os.path.join(OUTPUT, uid + ".txt")

    file.save(src_path)

    # 🔥 Clean audio for better STT (noise reduction)
    subprocess.run([
        "ffmpeg", "-y",
        "-i", src_path,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-af", "highpass=f=200,lowpass=f=3000,afftdn",
        clean_wav
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 🔥 High-accuracy transcription
    result = model.transcribe(
        clean_wav,
        language=lang,
        task="transcribe",
        temperature=0.0,
        no_speech_threshold=0.6,
        condition_on_previous_text=False
    )

    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(result["text"].strip())

    return send_file(out_txt, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
