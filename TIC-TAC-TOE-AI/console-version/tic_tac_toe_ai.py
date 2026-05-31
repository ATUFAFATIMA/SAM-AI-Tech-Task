HUMAN = "X"
AI = "O"
EMPTY = " "


def display_board(board):
    print()
    print(f" {board[0]} | {board[1]} | {board[2]} ")
    print("---+---+---")
    print(f" {board[3]} | {board[4]} | {board[5]} ")
    print("---+---+---")
    print(f" {board[6]} | {board[7]} | {board[8]} ")
    print()


def display_positions():
    print("Board positions:")
    print()
    print(" 1 | 2 | 3 ")
    print("---+---+---")
    print(" 4 | 5 | 6 ")
    print("---+---+---")
    print(" 7 | 8 | 9 ")
    print()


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


def get_human_move(board):
    while True:
        user_input = input("Enter your move (1-9): ").strip()

        if not user_input.isdigit():
            print("Please enter a number from 1 to 9.")
            continue

        position = int(user_input)

        if position < 1 or position > 9:
            print("Invalid position. Choose a number from 1 to 9.")
            continue

        move = position - 1

        if board[move] != EMPTY:
            print("That position is already taken. Choose another move.")
            continue

        return move


def play_game():
    board = [EMPTY] * 9

    print("=" * 40)
    print("Tic-Tac-Toe AI using Minimax Algorithm")
    print("=" * 40)
    print("You are X and the AI is O.")
    display_positions()

    while True:
        display_board(board)

        human_move = get_human_move(board)
        board[human_move] = HUMAN

        winner = check_winner(board)
        if winner:
            break

        ai_move = find_best_move(board)
        board[ai_move] = AI
        print(f"AI chose position {ai_move + 1}.")

        winner = check_winner(board)
        if winner:
            break

    display_board(board)

    if winner == HUMAN:
        print("You win!")
    elif winner == AI:
        print("AI wins!")
    else:
        print("It is a draw!")


if __name__ == "__main__":
    play_game()
