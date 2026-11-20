# Minimax agent for Connect 4 (depth-limited, no pruning).
#
# Board convention (same as Connect4MCTS.py / Board.create_board):
#   - board[row][col], row 0 is the TOP of the board
#   - 0 = player 1's piece, 1 = player 2's piece, 2 = empty
#   - turns: 0 = player 1, 1 = player 2
#
# Public interface (mirrors Connect4AB.move_board_alpha_beta so the
# AI-vs-AI runner can swap agents easily):
#   choose_move_minimax(board, player, depth) -> best column (or None if game over)
#   move_board_minimax(board, player, depth)  -> new board with that move played
#   get_minimax_stats()                       -> stats for the last search

import copy
import math
import sys
import time

import pygame

import Board

BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

Rows = 6
Cols = 7
EMPTY = 2

DEFAULT_DEPTH = 4

# Score for a guaranteed win/loss. Depth is subtracted so the agent prefers
# faster wins and slower losses.
WIN_SCORE = 100000

# Try centre columns first. Plain minimax visits every node regardless of
# order, but this makes ties break toward the centre (the stronger move).
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]

# Stats for the most recent search (same keys as alpha-beta, minus pruning).
Statistics_Minimax = {}


def new_minimax_stats():
    return {
        "nodes_visited": 0,
        "max_depth_reached": 0,
        "search_runtime": 0.0,
    }


def get_minimax_stats():
    return Statistics_Minimax


# ******** BOARD HELPERS **********

def valid_moves(board):
    # A column is playable if its top cell is empty
    return [c for c in COLUMN_ORDER if board[0][c] == EMPTY]


def next_open_row(board, col):
    # Lowest empty row in the column (pieces fall to the bottom)
    for r in range(Rows - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None


def drop_piece(board, col, player):
    # Return a NEW board with the player's piece dropped into col
    child = copy.deepcopy(board)
    child[next_open_row(board, col)][col] = player
    return child


def winner(board):
    # Return 0 or 1 if that player has four in a row, otherwise None
    for r in range(Rows):
        for c in range(Cols):
            p = board[r][c]
            if p == EMPTY:
                continue
            # horizontal
            if c + 3 < Cols and board[r][c+1] == p and board[r][c+2] == p and board[r][c+3] == p:
                return p
            # vertical
            if r + 3 < Rows and board[r+1][c] == p and board[r+2][c] == p and board[r+3][c] == p:
                return p
            # diagonal (down-right)
            if r + 3 < Rows and c + 3 < Cols and board[r+1][c+1] == p and board[r+2][c+2] == p and board[r+3][c+3] == p:
                return p
            # diagonal (up-right)
            if r - 3 >= 0 and c + 3 < Cols and board[r-1][c+1] == p and board[r-2][c+2] == p and board[r-3][c+3] == p:
                return p
    return None


def is_full(board):
    return all(board[0][c] != EMPTY for c in range(Cols))


# ******** EVALUATION FUNCTION **********

def score_window(window, player):
    # Score one group of 4 cells from `player`'s point of view.
    # Weights match the alpha-beta agent's get_utility_piece so the
    # two searches can be compared fairly.
    opponent = player ^ 1
    mine = window.count(player)
    theirs = window.count(opponent)

    if mine > 0 and theirs > 0:
        return 0  # blocked window: nobody can win here
    if mine == 4:
        return WIN_SCORE
    if mine == 3:
        return 50
    if mine == 2:
        return 10
    if mine == 1:
        return 2
    if theirs == 4:
        return -WIN_SCORE
    if theirs == 3:
        return -50
    if theirs == 2:
        return -10
    if theirs == 1:
        return -2
    return 0


def evaluate(board, player):
    # Heuristic value of a non-terminal board for `player`
    score = 0

    # Centre column control: centre pieces belong to the most windows
    centre = [board[r][Cols // 2] for r in range(Rows)]
    score += 3 * centre.count(player)
    score -= 3 * centre.count(player ^ 1)

    # horizontal windows
    for r in range(Rows):
        for c in range(Cols - 3):
            score += score_window([board[r][c+i] for i in range(4)], player)
    # vertical windows
    for r in range(Rows - 3):
        for c in range(Cols):
            score += score_window([board[r+i][c] for i in range(4)], player)
    # diagonal (down-right) windows
    for r in range(Rows - 3):
        for c in range(Cols - 3):
            score += score_window([board[r+i][c+i] for i in range(4)], player)
    # diagonal (up-right) windows
    for r in range(3, Rows):
        for c in range(Cols - 3):
            score += score_window([board[r-i][c+i] for i in range(4)], player)

    return score


# ******** MINIMAX ALGORITHM **********

def minimax(board, depth, max_depth, to_move, player):
    # Return the minimax value of `board` for `player`.
    #   depth     - how many plies below the root this node is
    #   to_move   - whose turn it is on this board
    #   player    - the agent we are choosing a move for (the MAX player)
    Statistics_Minimax["nodes_visited"] += 1
    if depth > Statistics_Minimax["max_depth_reached"]:
        Statistics_Minimax["max_depth_reached"] = depth

    # Terminal states: someone won, or the board is full (draw)
    won = winner(board)
    if won == player:
        return WIN_SCORE - depth
    if won is not None:
        return -WIN_SCORE + depth
    if is_full(board):
        return 0

    # Depth limit reached: estimate with the heuristic
    if depth == max_depth:
        return evaluate(board, player)

    if to_move == player:
        # MAX node: the agent picks the best child
        best = -math.inf
        for col in valid_moves(board):
            value = minimax(drop_piece(board, col, to_move), depth + 1, max_depth, to_move ^ 1, player)
            best = max(best, value)
        return best
    else:
        # MIN node: the opponent picks the worst child for the agent
        best = math.inf
        for col in valid_moves(board):
            value = minimax(drop_piece(board, col, to_move), depth + 1, max_depth, to_move ^ 1, player)
            best = min(best, value)
        return best


def choose_move_minimax(board, player, depth=DEFAULT_DEPTH):
    # Return the best column for `player`, or None if the game is already over
    global Statistics_Minimax
    Statistics_Minimax = new_minimax_stats()
    start_time = time.perf_counter()

    if winner(board) is not None or is_full(board):
        return None

    best_value = -math.inf
    best_col = None
    for col in valid_moves(board):
        value = minimax(drop_piece(board, col, player), 1, depth, player ^ 1, player)
        # strict ">" keeps the earlier (more central) column on ties
        if value > best_value:
            best_value = value
            best_col = col

    Statistics_Minimax["search_runtime"] = time.perf_counter() - start_time
    return best_col


def move_board_minimax(board, player, depth=DEFAULT_DEPTH):
    # Same shape as Connect4AB.move_board_alpha_beta: return the board
    # after minimax plays its move (or the unchanged board if game over)
    col = choose_move_minimax(board, player, depth)
    if col is None:
        return copy.deepcopy(board)
    return drop_piece(board, col, player)


# ******** HUMAN vs MINIMAX (pygame) **********

PIECE_COLOURS = {0: YELLOW, 1: RED}


def draw_board(board, screen, SQAIZE, RADIUS):
    for c in range(Cols):
        for r in range(Rows):
            pygame.draw.rect(screen, BLUE, (c*SQAIZE, r*SQAIZE+SQAIZE, SQAIZE, SQAIZE))
            colour = PIECE_COLOURS.get(board[r][c], BLACK)
            pygame.draw.circle(screen, colour, (int(c*SQAIZE+SQAIZE/2), int(r*SQAIZE+SQAIZE+SQAIZE/2)), RADIUS)
    pygame.display.update()


def game_driver(screen, SQAIZE, width, RADIUS, depth=DEFAULT_DEPTH, human=0):
    # Human (player `human`) vs minimax. Player 0 always moves first.
    board = Board.create_board()
    ai = human ^ 1
    turn = 0
    draw_board(board, screen, SQAIZE, RADIUS)

    while winner(board) is None and not is_full(board):
        if turn == ai:
            board = move_board_minimax(board, ai, depth)
            stats = get_minimax_stats()
            print("Minimax (depth", depth, ") nodes:", stats["nodes_visited"],
                  "time: %.3fs" % stats["search_runtime"])
            draw_board(board, screen, SQAIZE, RADIUS)
            turn ^= 1
            continue

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))
                pygame.draw.circle(screen, PIECE_COLOURS[human], (event.pos[0], int(SQAIZE/2)), RADIUS)
                pygame.display.update()
            if event.type == pygame.MOUSEBUTTONDOWN:
                col = int(math.floor(event.pos[0] / SQAIZE))
                if 0 <= col < Cols and board[0][col] == EMPTY:
                    board = drop_piece(board, col, human)
                    pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))
                    draw_board(board, screen, SQAIZE, RADIUS)
                    turn ^= 1
                    break

    result = winner(board)
    if result is None:
        print("DRAW!")
    elif result == human:
        print("You win!")
    else:
        print("Minimax wins!")
    pygame.time.wait(3000)


def main():
    pygame.init()
    SQAIZE = 100
    width = Cols * SQAIZE
    height = (Rows + 1) * SQAIZE
    RADIUS = int(SQAIZE/2 - 3)
    screen = pygame.display.set_mode((width, height))
    pygame.display.update()
    game_driver(screen, SQAIZE, width, RADIUS)


if __name__ == '__main__':
    main()
