import re
from datetime import datetime


BOT_NAME = "BuddyBot"
user_name = ""


def normalize(text):
    """Prepare user input for easier rule matching."""
    return text.lower().strip()


def contains_any(text, keywords):
    return any(keyword in text for keyword in keywords)


def get_response(user_input):
    global user_name
    message = normalize(user_input)

    if not message:
        return "Please type something so I can help you."

    if contains_any(message, ["bye", "goodbye", "exit", "quit"]):
        return "Goodbye! Have a great day."

    name_match = re.search(r"\b(my name is|i am|i'm)\s+([a-zA-Z]+)\b", message)
    if name_match:
        user_name = name_match.group(2).title()
        return f"Nice to meet you, {user_name}!"

    if "what is my name" in message or "do you know my name" in message:
        if user_name:
            return f"Your name is {user_name}."
        return "I do not know your name yet. You can tell me by typing 'my name is Rahul'."

    if contains_any(message, ["hello", "hi", "hey", "greetings", "good morning", "good evening"]):
        return "Hello! I am BuddyBot. How can I help you today?"

    if contains_any(message, ["help", "what can you do", "commands"]):
        return (
            "I can answer basic questions about greetings, your name, time, "
            "weather, internship tasks, and simple study tips. Type 'bye' to exit."
        )

    if "your name" in message or "who are you" in message:
        return "I am BuddyBot, a simple rule-based chatbot made using Python."

    if "time" in message:
        current_time = datetime.now().strftime("%I:%M %p")
        return f"The current time is {current_time}."

    if contains_any(message, ["internship", "task", "project"]):
        return (
            "For your internship, start with small clear projects. "
            "A chatbot, recommendation system, and tic-tac-toe AI are good choices."
        )

    if contains_any(message, ["weather", "rain", "temperature"]):
        return "I cannot check live weather yet, but you can add a weather API later."

    if contains_any(message, ["study", "learn", "prepare", "tips"]):
        return (
            "Break the topic into small parts, practice daily, and explain your code "
            "in simple words after finishing it."
        )

    if re.search(r"\b(thank you|thanks|thx)\b", message):
        return "You are welcome!"

    if contains_any(message, ["sad", "tired", "stressed", "confused"]):
        return "Take a short break, then try one small step. You can do this."

    return "Sorry, I do not understand that yet. Type 'help' to see what I can answer."


def run_chatbot():
    print("=" * 50)
    print(f"{BOT_NAME}: Hello! I am a rule-based chatbot.")
    print(f"{BOT_NAME}: Type 'help' for options or 'bye' to exit.")
    print("=" * 50)

    while True:
        user_input = input("You: ")
        response = get_response(user_input)
        print(f"{BOT_NAME}: {response}")

        if normalize(user_input) in ["bye", "goodbye", "exit", "quit"]:
            break


if __name__ == "__main__":
    run_chatbot()
