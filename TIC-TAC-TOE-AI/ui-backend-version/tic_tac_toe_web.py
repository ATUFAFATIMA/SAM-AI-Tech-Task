import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


HUMAN = "X"
AI = "O"
EMPTY = ""
HOST = "localhost"
PORT = 8000


def check_winner(board):
    winning_combinations = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6),
    ]

    for a, b, c in winning_combinations:
        if board[a] == board[b] == board[c] and board[a] != EMPTY:
            return board[a]

    if EMPTY not in board:
        return "Draw"

    return None


def get_available_moves(board):
    return [index for index, value in enumerate(board) if value == EMPTY]


def minimax(board, is_ai_turn):
    winner = check_winner(board)

    if winner == AI:
        return 1
    if winner == HUMAN:
        return -1
    if winner == "Draw":
        return 0

    if is_ai_turn:
        best_score = -float("inf")

        for move in get_available_moves(board):
            board[move] = AI
            score = minimax(board, False)
            board[move] = EMPTY
            best_score = max(best_score, score)

        return best_score

    best_score = float("inf")

    for move in get_available_moves(board):
        board[move] = HUMAN
        score = minimax(board, True)
        board[move] = EMPTY
        best_score = min(best_score, score)

    return best_score


def find_best_move(board):
    best_score = -float("inf")
    best_move = None

    for move in get_available_moves(board):
        board[move] = AI
        score = minimax(board, False)
        board[move] = EMPTY

        if score > best_score:
            best_score = score
            best_move = move

    return best_move


def create_ai_response(board):
    winner = check_winner(board)

    if winner:
        return {
            "board": board,
            "aiMove": None,
            "winner": winner,
            "message": get_status_message(winner),
        }

    ai_move = find_best_move(board)

    if ai_move is not None:
        board[ai_move] = AI

    winner = check_winner(board)

    return {
        "board": board,
        "aiMove": ai_move,
        "winner": winner,
        "message": get_status_message(winner),
    }


def get_status_message(winner):
    if winner == HUMAN:
        return "You win!"
    if winner == AI:
        return "AI wins!"
    if winner == "Draw":
        return "It is a draw!"

    return "Your turn."


class TicTacToeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ["/", "/index.html"]:
            self.send_file("tic_tac_toe_ui.html", "text/html")
            return

        self.send_error(404, "File not found")

    def do_POST(self):
        if self.path != "/api/move":
            self.send_error(404, "API not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        request_body = self.rfile.read(content_length)

        try:
            data = json.loads(request_body)
            board = data.get("board", [])

            if not is_valid_board(board):
                raise ValueError("Invalid board")

            response = create_ai_response(board)
            self.send_json(response)
        except (json.JSONDecodeError, ValueError):
            self.send_json({"error": "Invalid request"}, status=400)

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


def is_valid_board(board):
    if not isinstance(board, list) or len(board) != 9:
        return False

    return all(value in [HUMAN, AI, EMPTY] for value in board)


def run_server():
    server = HTTPServer((HOST, PORT), TicTacToeHandler)
    print(f"Tic-Tac-Toe AI web app running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server.")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
