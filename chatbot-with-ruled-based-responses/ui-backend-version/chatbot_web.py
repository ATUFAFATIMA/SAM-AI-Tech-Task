import json
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


HOST = "localhost"
PORT = 8002
BOT_NAME = "BuddyBot"
user_name = ""


def normalize(text):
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


class ChatbotHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ["/", "/index.html"]:
            self.send_file("chatbot_ui.html", "text/html")
            return

        self.send_error(404, "Not found")

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404, "API not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        request_body = self.rfile.read(content_length)

        try:
            data = json.loads(request_body)
            user_message = data.get("message", "")
            bot_response = get_response(user_message)
            self.send_json(
                {
                    "botName": BOT_NAME,
                    "response": bot_response,
                }
            )
        except json.JSONDecodeError:
            self.send_json({"error": "Invalid JSON"}, status=400)

    def send_file(self, filename, content_type):
        file_path = Path(__file__).with_name(filename)

        if not file_path.exists():
            self.send_error(404, "File not found")
            return

        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, data, status=200):
        content = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format, *args):
        return


def run_server():
    server = HTTPServer((HOST, PORT), ChatbotHandler)
    print(f"Rule-based chatbot web app running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
