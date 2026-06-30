from fastapi import FastAPI
from fastapi.responses import FileResponse
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import random
import re
import os
import tempfile
import asyncio
import edge_tts

# -------------------------------
# CONFIG
# -------------------------------
MODEL_DIR = "model/motivabox"
DATA_FILE = "data/motivational_quotes_clean.txt"

MAX_NEW_TOKENS = 40
TEMPERATURE = 0.6
TOP_P = 0.85
TOP_K = 40
REPETITION_PENALTY = 1.2

# -------------------------------
# LOAD MODEL
# -------------------------------
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, local_files_only=True)
model.eval()

# -------------------------------
# FALLBACK SENTENCES
# -------------------------------
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        fallback_sentences = [l.strip() for l in f if l.strip()]
else:
    fallback_sentences = [
        "You are adorable.",
        "Have a lovely day!",
        "You make the world brighter.",
        "Sending you a warm hug.",
        "Your smile is contagious!"
    ]

# -------------------------------
# FASTAPI APP
# -------------------------------
app = FastAPI()

# -------------------------------
# GENERATE CUTE SENTENCE
# -------------------------------
def generate_sentence():
    prompt = random.choice([
        "A cute and sweet phrase:",
        "Something kind and adorable:",
        "A heartwarming message:",
        "A gentle compliment:"
    ])

    inputs = tokenizer(prompt, return_tensors="pt")

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=True,
            temperature=TEMPERATURE,
            top_p=TOP_P,
            top_k=TOP_K,
            repetition_penalty=REPETITION_PENALTY,
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.eos_token_id
        )

    text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    match = re.search(r"(.+?[.!?])", text)
    sentence = match.group(1).strip() if match else text.strip()

    if len(sentence.split()) > 30:
        sentence = random.choice(fallback_sentences)

    return sentence

# -------------------------------
# JSON ENDPOINT
# -------------------------------
@app.get("/generate")
def generate_json():
    return {"sentence": generate_sentence()}

# -------------------------------
# AUDIO WAV ENDPOINT (ESP32 READY)
# -------------------------------
@app.get("/generate_tts")
async def generate_tts():
    sentence = generate_sentence()
    print(f"[Motivabox] Phrase générée : {sentence}")
    temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav").name

    # Utilisation de Edge-TTS
    communicate = edge_tts.Communicate(sentence, "en-GB-RyanNeural")  # Voix anglaise britannique
    await communicate.save(temp_wav)

    return FileResponse(
        temp_wav,
        media_type="audio/wav",
        filename="motivabox.wav"
    )

# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
