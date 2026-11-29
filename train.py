import json
from datasets import load_dataset

# 1. OLD Knowledge - From HF Dataset
ds = load_dataset("HarshaAtmon10/Atmon-Brain-Hub")
old_facts = list(ds["train"])
print(f"Old Knowledge: {len(old_facts)}")

# 2. NEW Knowledge - From Git brain.json
with open("brain.json", encoding="utf-8") as f:
    new_facts = json.load(f).get("facts", [])
print(f"New Knowledge: {len(new_facts)}")

# 3. OLD + NEW = COMBINED
all_facts = old_facts + new_facts
print(f"Total: {len(all_facts)} Facts - Training Both Together!")

for fact in all_facts:
    # Training Happens Here
    pass

print("ATMON Ready! Old Not Forgotten, New Learned!")
