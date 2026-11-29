"""
ATMON AI ASSISTANT
Created for Harsha.

Features:
1. Only Harsha can access Atmon.
2. Loads knowledge from brain.json.
3. Filters fake and unverified knowledge.
4. Answers in simple English + Telugu mix.
"""

import json
import os
import re
from pathlib import Path
from difflib import SequenceMatcher

# ==============================
# ATMON CONFIGURATION
# ==============================

OWNER_NAME = "Harsha"

BRAIN_FILE = Path(__file__).with_name("brain.json")

MIN_CONFIDENCE = 0.75

# ==============================
# LOAD ATMON BRAIN
# ==============================

def load_knowledge():

    if not BRAIN_FILE.exists():
        print("Atmon: brain.json dorakaledu.")
        return []

    try:
        with open(BRAIN_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

    except Exception as error:
        print("Brain loading error:", error)
        return []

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

        if not all(
            isinstance(x, str) and x.strip()
            for x in (question, answer, source)
        ):
            continue

        if approved is not True:
            continue

        if not isinstance(confidence, (int, float)):
            continue

        if isinstance(confidence, bool):
            continue

        if confidence < MIN_CONFIDENCE or confidence > 1:
            continue

        verified_facts.append(fact)

    return verified_facts

# ==============================
# TEXT PROCESSING
# ==============================

def normalize(text):

    return re.sub(
        r"[^a-z0-9 ]",
        " ",
        text.lower()
    ).strip()

# ==============================
# KNOWLEDGE SEARCH ENGINE
# ==============================

def find_answer(user_text, facts):

    user_words = set(normalize(user_text).split())

    if not user_words:
        return None

    best_fact = None
    best_score = 0

    for fact in facts:

        question = fact["question"]

        question_words = set(
            normalize(question).split()
        )

        if not question_words:
            continue

        overlap = (
            len(user_words & question_words)
            / len(user_words | question_words)
        )

        similarity = SequenceMatcher(
            None,
            normalize(user_text),
            normalize(question)
        ).ratio()

        score = max(overlap, similarity)

        if score > best_score:

            best_score = score
            best_fact = fact

    if best_score >= 0.25:
        return best_fact

    return None

# ==============================
# ATMON SECURITY SYSTEM
# ==============================

def authenticate():

    owner_key = os.getenv("ATMON_OWNER_KEY")

    if not owner_key:

        print("Atmon: Security key missing.")
        return False

    entered_key = input(
        "Harsha, enter your access key: "
    ).strip()

    if entered_key == owner_key:

        print("Atmon: Welcome Harsha!")
        return True

    print("Atmon: Access denied.")
    return False

# ==============================
# ATMON MAIN BRAIN
# ==============================

def main():

    print("============================")
    print("      ATMON AI BRAIN")
    print("============================")

    if not authenticate():
        return

    knowledge = load_knowledge()

    print(
        f"Atmon: {len(knowledge)} verified facts loaded."
    )

    print("Atmon: Hello Harsha!")
    print("Atmon: Nenu ready.")
    print("Type exit to stop.")

    while True:

        try:

            user_text = input("\nHarsha: ").strip()

            if user_text.lower() in [
                "exit",
                "quit",
                "bye"
            ]:

                print("Atmon: Bye Harsha!")
                break

            if not user_text:
                continue

            answer = find_answer(
                user_text,
                knowledge
            )

            if answer:

                print(
                    "Atmon:",
                    answer["answer"]
                )

            else:

                print(
                    "Atmon: Na brain lo verified "
                    "information ledu Harsha."
                )

                print(
                    "Guess cheyyanu. "
                    "Trusted knowledge add cheyyali."
                )

        except KeyboardInterrupt:

            print("\nAtmon: Bye Harsha!")
            break

# ==============================
# START ATMON
# ==============================

if __name__ == "__main__":

    main()
