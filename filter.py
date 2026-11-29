"""
OMEGA-BRAIN
Knowledge Security Filter

Only HarshaAtmon10 can add knowledge.
Blocks unsafe words.
"""

# Authorized user
AUTHORIZED_USER = "HarshaAtmon10"

# Blocked words
BLOCKED_WORDS = [
    "fake",
    "lie",
    "hack"
]


def check_user(username):

    if username == AUTHORIZED_USER:
        return True

    return False


def filter_knowledge(username, knowledge):

    # Check user permission
    if not check_user(username):
        return "Blocked"

    # Check empty knowledge
    if not isinstance(knowledge, str) or not knowledge.strip():
        return "Blocked"

    # Convert text to lowercase
    text = knowledge.lower()

    # Check blocked words
    for word in BLOCKED_WORDS:

        if word in text.split():
            return "Blocked"

    # Knowledge passed the filter
    return "Approved"


# Test the filter
if __name__ == "__main__":

    username = input("Enter username: ")

    knowledge = input("Enter knowledge: ")

    result = filter_knowledge(
        username,
        knowledge
    )

    print("OMEGA-BRAIN:", result)
