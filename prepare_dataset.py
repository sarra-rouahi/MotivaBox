import os
from datasets import load_dataset

# -------------------------------
# Configuration
# -------------------------------
OUTPUT_FILE = "data/motivational_quotes_clean.txt"
MAX_WORDS = 15  # max words per quote to keep it short

# Optional: add your cute fallback sentences to the dataset
kind_fallbacks = [
    "Smile, you’re doing great!",
    "A little pause can do wonders.",
    "You are enough, right now.",
    "Take a breath, it’s okay.",
    "Small steps lead to big wins.",
    "You make today brighter.",
    "Keep going, you’ve got this!",
    "Kindness starts with yourself.",
    "Every effort counts, remember that.",
    "You deserve a happy moment today."
]

# -------------------------------
# Load dataset
# -------------------------------
print("📥 Loading motivational quotes dataset...")
dataset = load_dataset("didrikSkjelbred/Motivational-Quotes")
quotes = [item['quote'].strip() for item in dataset['train'] if item['quote'].strip()]

print(f"Total quotes loaded: {len(quotes)}")

# -------------------------------
# Filter short, friendly quotes
# -------------------------------
def is_short_quote(quote):
    words = quote.split()
    if len(words) > MAX_WORDS:
        return False
    # remove quotes with too abstract/philosophical words
    banned_phrases = ["world", "universe", "life is", "nothing matters", "people react"]
    for phrase in banned_phrases:
        if phrase in quote.lower():
            return False
    return True

filtered_quotes = [q for q in quotes if is_short_quote(q)]

# Add fallback sentences
filtered_quotes.extend(kind_fallbacks)

print(f"Quotes after filtering & adding fallbacks: {len(filtered_quotes)}")

# -------------------------------
# Save to text file
# -------------------------------
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    for quote in filtered_quotes:
        # Ensure sentence ends with punctuation
        quote = quote.strip()
        if quote and quote[-1] not in '.!?':
            quote += "."
        f.write(quote + "\n")

print(f"Clean dataset saved to: {OUTPUT_FILE} ✅")
