"""
OMEGA-BRAIN
ATMON Knowledge Loader

Owner: Harsha
Dataset: HarshaAtmon10/Atmon-Brain-Hub

Features:
1. Loads brain.json from Hugging Face
2. Filters only approved + verified facts
3. Answers only from trusted knowledge
4. If not found, says "I don't know"
"""

import json
import os
from difflib import SequenceMatcher
from huggingface_hub import hf_hub_download

# =========================
# CONFIGURATION
# =========================

DATASET_ID = "HarshaAtmon10/Atmon-Brain-Hub"
FILE_NAME = "brain.json"
MIN_CONFIDENCE = 0.75

# =========================
# LOAD BRAIN FROM HUGGING FACE
# =========================

def load_brain():

    try:
        file_path = hf_hub_download(
            repo_id=DATASET_ID,
            filename=FILE_NAME,
            repo_type="dataset",
            token=os.getenv("HF_TOKEN")
        )

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        # Changed: brain.json uses "facts", not "knowledge"
        facts = data.get("facts", [])

        verified_facts = []

        for fact in facts:
            if not isinstance(fact, dict):
                continue

            question = fact.get("question")
            answer = fact.get("answer")
            source = fact.get("source")
            confidence = fact.get("confidence", 0)
            approved = fact.get("approved", False)

            # Fake knowledge filter
            if not all(isinstance(x, str) and x.strip() for x in (question, answer, source)):
                continue

            if approved is not True:
                continue

            if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
                continue

            if confidence < MIN_CONFIDENCE or confidence > 1:
                continue

            verified_facts.append(fact)

        print("ATMON: Brain loaded successfully!")
        print("Knowledge items:", len(verified_facts))

        return verified_facts

    except Exception as error:
        print("ATMON: Brain loading failed:", error)
        return []

# =========================
# SEARCH KNOWLEDGE
# =========================

def search_answer(question, knowledge):

    if not isinstance(question, str) or not question.strip():
        return "I don't know, please teach me Harsha."

    best_match = None
    best_score = 0

    question = question.lower().strip()

    for item in knowledge:

        if not isinstance(item, dict):
            continue

        stored_question = item.get("question", "")
        answer = item.get("answer", "")

        if not isinstance(stored_question, str):
            continue

        if not isinstance(answer, str) or not answer.strip():
            continue

        score = SequenceMatcher(
            None,
            question,
            stored_question.lower().strip()
        ).ratio()

        if score > best_score:
            best_score = score
            best_match = answer

    # Minimum matching score
    if best_score >= 0.65 and best_match:
        return best_match

    return "I don't know, please teach me Harsha."

# =========================
# ATMON KNOWLEDGE SYSTEM
# =========================

if __name__ == "__main__":

    brain = load_brain()

    while True:

        question = input("\nHarsha: ")

        if question.lower() in ["exit", "quit"]:
            print("ATMON: Goodbye Harsha!")
            break

        answer = search_answer(question, brain)

        print("ATMON:", answer)
