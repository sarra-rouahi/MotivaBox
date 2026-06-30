from transformers import AutoTokenizer, AutoModelForCausalLM
import re
import torch
import random
import os

# -------------------------------
# Config
# -------------------------------
MODEL_DIR = "model/motivabox"
DATA_FILE = "data/motivational_quotes_clean.txt"

MAX_NEW_TOKENS = 20
TEMPERATURE = 0.8
TOP_P = 0.9
TOP_K = 50
REPETITION_PENALTY = 1.3

# -------------------------------
# Load model & tokenizer
# -------------------------------
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, local_files_only=True)
model.eval()

# -------------------------------
# Load cleaned sentences for fallback
# -------------------------------
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        cleaned_sentences = [line.strip() for line in f if line.strip()]
else:
    cleaned_sentences = []

# -------------------------------
# Generate sentence
# -------------------------------
prompts = [
    "You're adorable and amazing! Here's something sweet:",
    "Hey, something cute for you:",
    "A little sweetness just for you:",
    "You deserve kindness, so here's this:"
]

prompt = random.choice(prompts)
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

# -------------------------------
# Extract single sentence
# -------------------------------
match = re.search(r'(.+?[.!?])', text)
if match:
    sentence = match.group(1).strip()
else:
    sentence = text.strip()

# Ensure sentence ends with punctuation
if sentence and sentence[-1] not in '.!?':
    sentence += "."

# Keep it short (max 15 words)
words = sentence.split()
if len(words) > 15 and cleaned_sentences:
    sentence = random.choice(cleaned_sentences)

# Fallback if sentence too weird or long
if not sentence or len(sentence) > 100 or len(sentence.split()) > 15:
    sentence = random.choice(cleaned_sentences)

# -------------------------------
# Output
# -------------------------------
print(sentence)
