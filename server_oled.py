from fastapi import FastAPI
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import random
import re
import os

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
MODEL_DIR = "model/motivabox"
DATA_FILE = "data/motivational_quotes_clean.txt"

MAX_NEW_TOKENS = 40
TEMPERATURE = 0.6
TOP_P = 0.85
TOP_K = 40
REPETITION_PENALTY = 1.2

# OLED 128x64 (police ~6x10)
OLED_MAX_CHARS_PER_LINE = 21
OLED_MAX_LINES = 6
OLED_MAX_CHARS = OLED_MAX_CHARS_PER_LINE * OLED_MAX_LINES

# --------------------------------------------------
# LOAD MODEL
# --------------------------------------------------
tokenizer = AutoTokenizer.from_pretrained(
    MODEL_DIR,
    local_files_only=True
)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_DIR,
    local_files_only=True
)

model.eval()

# --------------------------------------------------
# FALLBACK SENTENCES (short & positive)
# --------------------------------------------------
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        fallback_sentences = [l.strip() for l in f if l.strip() and len(l.split()) <= 10]
else:
    fallback_sentences = [
        "You are amazing.",
        "Keep smiling.",
        "You are adorable.",
        "Don’t stop being you.",
        "Have a great day.",
        "Believe in yourself.",
        "You are doing great.",
        "Stay positive.",
        "You matter.",
        "Shine bright."
    ]

# --------------------------------------------------
# FASTAPI APP
# --------------------------------------------------
app = FastAPI(title="Motivabox OLED Server")

# --------------------------------------------------
# TEXT GENERATION (short phrases only)
# --------------------------------------------------
def generate_sentence():
    prompt = random.choice([
        "Short motivational phrase:",
        "Tiny positive message:",
        "Cute compliment:",
        "Kind words:"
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

    # Prendre première phrase
    match = re.search(r"(.+?[.!?])", text)
    sentence = match.group(1).strip() if match else text.strip()

    # ✅ Reject long sentences (>10 words)
    if len(sentence.split()) > 10 or len(sentence) > OLED_MAX_CHARS:
        sentence = random.choice(fallback_sentences)

    return sentence

# --------------------------------------------------
# WRAP TEXT FOR OLED
# --------------------------------------------------
def wrap_for_oled(text, max_chars=OLED_MAX_CHARS_PER_LINE, max_lines=OLED_MAX_LINES):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        if len(current_line + " " + word) <= max_chars:
            current_line = (current_line + " " + word).strip()
        else:
            lines.append(current_line)
            current_line = word

        if len(lines) >= max_lines:
            break

    if current_line and len(lines) < max_lines:
        lines.append(current_line)

    return lines

# --------------------------------------------------
# API ENDPOINT FOR ESP32 + OLED
# --------------------------------------------------
@app.get("/generate")
def generate_for_esp32():
    sentence = generate_sentence()
    lines = wrap_for_oled(sentence)

    print("[Motivabox] Phrase :", sentence)
    print("[Motivabox] OLED lines :", lines)

    return {
        "sentence": sentence,
        "lines": lines,
        "line_count": len(lines)
    }

# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",   # accessible depuis ESP32
        port=8000
    )
