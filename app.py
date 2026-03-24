from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import tempfile
import os
from deepface import DeepFace

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

EMOJI_MAP = {
    "happy":    "😄",
    "sad":      "😢",
    "angry":    "😠",
    "surprise": "😲",
    "fear":     "😨",
    "disgust":  "🤢",
    "neutral":  "😐"
}

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/predict_emotion")
async def predict_emotion(file: UploadFile = File(...)):
    contents = await file.read()

    # Save uploaded image to a temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        analysis = DeepFace.analyze(
            img_path=tmp_path,
            actions=["emotion"],
            enforce_detection=False
        )
        emotions     = analysis[0]["emotion"]
        dominant     = analysis[0]["dominant_emotion"]
        confidence   = round(emotions[dominant], 2)
        all_emotions = {k: round(v, 2) for k, v in emotions.items()}
        emoji        = EMOJI_MAP.get(dominant, "🙂")

        return {
            "result":       f"{emoji} {dominant.capitalize()} Detected!",
            "emotion":      dominant,
            "confidence":   confidence,
            "all_emotions": all_emotions
        }
    except Exception as e:
        return {
            "error":  str(e),
            "result": "⚠️ Could not analyse image. Please try a clearer face photo."
        }
    finally:
        os.unlink(tmp_path)