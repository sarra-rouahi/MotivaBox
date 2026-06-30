import os
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling
)
from transformers import TextDataset

# Dossiers
DATA_DIR = "data"
MODEL_DIR = "model/motivabox"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# 1️⃣ Charger le dataset
print("📥 Chargement du dataset...")
dataset = load_dataset("didrikSkjelbred/Motivational-Quotes")

quotes = [q["quote"] for q in dataset["train"]]

data_file = os.path.join(DATA_DIR, "motivational_quotes_clean.txt")
with open(data_file, "w", encoding="utf-8") as f:
    for q in quotes:
        f.write(q.strip() + "\n")

print(f"✅ Dataset prêt : {len(quotes)} phrases")

# 2️⃣ Charger le modèle
print("🤖 Chargement du modèle...")
tokenizer = AutoTokenizer.from_pretrained("distilgpt2")
model = AutoModelForCausalLM.from_pretrained("distilgpt2")

tokenizer.pad_token = tokenizer.eos_token

# 3️⃣ Dataset HF
dataset_text = TextDataset(
    tokenizer=tokenizer,
    file_path=data_file,
    block_size=128
)

collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False
)

# 4️⃣ Entraînement
training_args = TrainingArguments(
    output_dir=MODEL_DIR,
    overwrite_output_dir=True,
    num_train_epochs=5,
    per_device_train_batch_size=8,
    logging_steps=100,
    save_steps=500,
    save_total_limit=1
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset_text,
    data_collator=collator
)

print("🚀 Entraînement...")
trainer.train()

# 5️⃣ Sauvegarde
trainer.save_model(MODEL_DIR)
tokenizer.save_pretrained(MODEL_DIR)

print("🎉 Modèle sauvegardé avec succès")
