# ATMON GENIUS TRAINER - Created by Harsha
import json
from datasets import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model

print("🐙 ATMON Training Start...")

# 1. Brain.json ni Load Cheyyi - Idi Nee Dataset
with open("brain.json", "r", encoding="utf-8") as f:
    data = json.load(f)

facts = data.get("facts", [])
print(f"Facts Found: {len(facts)}")

# 2. Dataset Format lo Marchu
texts = []
for item in facts:
    q = item.get("question", "")
    a = item.get("answer", "")
    text = f"<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n{a}<|im_end|>"
    texts.append({"text": text})

dataset = Dataset.from_list(texts)

# 3. LFM Model ni Load Cheyyi
model_id = "LiquidAI/LFM2-1.2B"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id)

# 4. LoRA - Chinna Training, Pedda Genius
peft_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, peft_config)

# 5. Training Start
args = TrainingArguments(
    output_dir="atmon-model",
    per_device_train_batch_size=1,
    num_train_epochs=3,
    logging_steps=1,
    save_strategy="epoch"
)

def tokenize(batch):
    return tokenizer(batch["text"], truncation=True, max_length=512, padding="max_length")

tokenized = dataset.map(tokenize)

trainer = Trainer(model=model, args=args, train_dataset=tokenized)
trainer.train()

# 6. Save
trainer.save_model("atmon-model")
print("✅ ATMON GENIUS READY!")
