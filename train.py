import json
from datasets import load_dataset, Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model
from transformers import TrainingArguments, Trainer, DataCollatorForLanguageModeling

# 1. Load Old + New Knowledge
ds = load_dataset("HarshaAtmon10/Atmon-Brain-Hub")
old_facts = list(ds["train"])

try:
    with open("brain.json", encoding="utf-8") as f:
        new_facts = json.load(f).get("facts", [])
except:
    new_facts = []

all_facts = old_facts + new_facts
print(f"Total Training Data: {len(all_facts)}")

# 2. Load LFM Base Model + Apply LoRA
base_model = "LiquidAI/LFM2-1.2B"
model = AutoModelForCausalLM.from_pretrained(base_model, trust_remote_code=True)
tokenizer = AutoTokenizer.from_pretrained(base_model)
tokenizer.pad_token = tokenizer.eos_token

lora_config = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj","v_proj","k_proj","o_proj"], lora_dropout=0.05, task_type="CAUSAL_LM")
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# 3. Prepare Training Data
def format_data(facts):
    texts = []
    for fact in facts:
        q = fact.get("question", "")
        a = fact.get("answer", "")
        texts.append(f"User: {q}\nATMON: {a}{tokenizer.eos_token}")
    return texts

texts = format_data(all_facts)
tokenized = tokenizer(texts, truncation=True, padding=True, max_length=256, return_tensors="pt")

# 4. Train Model
args = TrainingArguments(output_dir="./output", per_device_train_batch_size=2, num_train_epochs=3, logging_steps=5, save_steps=50)
trainer = Trainer(model=model, args=args, train_dataset=tokenized["input_ids"], data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False))
trainer.train()

# 5. Push Trained Knowledge Back to Dataset
final_ds = Dataset.from_list(all_facts)
final_ds.push_to_hub("HarshaAtmon10/Atmon-Brain-Hub")
model.save_pretrained("atmon-lora")
print("Training Done! Knowledge Saved Back to Dataset!")
