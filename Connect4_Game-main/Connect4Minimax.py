# Minimax agent for Connect 4 (depth-limited, no pruning).
#
# how minimax is supposed to work...
#   The AI picks a move by imagining the future as a tree of possible games:
#     - The root is the current board
#     - Each child is the board after one possible move
#     - Turns alternate down the tree: AI, opponent, AI, opponent, ...
#   On the AI's turns (MAX nodes) it picks the move with the HIGHEST score.
#   On the opponent's turns (MIN nodes) it assumes the opponent picks the
#   move with the LOWEST score for the AI (i.e. the opponent plays perfectly).
#   Scores start at the bottom of the tree and are passed back up, taking the
#   max or min at each level, until the root knows which move is best.
#
#   Connect 4 has far too many positions to search to the end of the game,
#   so we only look `depth` moves ahead. When we stop, we GUESS how good the
#   board is with an evaluation function (see evaluate() below).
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

import copy      # deepcopy: make independent copies of the board
import math      # math.inf (infinity) and math.floor
import sys       # sys.exit() when the pygame window is closed
import time      # time.perf_counter() to measure how long a search takes

import pygame    # draws the game window for human vs minimax

import Board     # only used for Board.create_board() (makes an empty board)

# Colours as (Red, Green, Blue) values, used by pygame
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

# Board size and the value that marks an empty cell
Rows = 6
Cols = 7
EMPTY = 2

# How many moves ahead minimax looks by default.
# Each extra level multiplies the work by about 7 (one branch per column):
#   depth 4 ~ 2,800 boards (~0.2s), depth 5 ~ 19,600 boards (~1.2s)
DEFAULT_DEPTH = 4

# Score for a guaranteed win/loss. Depth is subtracted so the agent prefers
# faster wins and slower losses.
# It is much bigger than any score evaluate() can give, so a real win
# always beats a board that just "looks good".
WIN_SCORE = 100000

# Try centre columns first. Plain minimax visits every node regardless of
# order, but this makes ties break toward the centre (the stronger move).
# (With alpha-beta, good move ordering would also make pruning faster.)
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]

# Stats for the most recent search (same keys as alpha-beta, minus pruning).
# Reset at the start of every choose_move_minimax() call.
Statistics_Minimax = {}


def new_minimax_stats():
    # Fresh, zeroed stats for a new search
    return {
        "nodes_visited": 0,       # how many boards minimax() looked at
        "max_depth_reached": 0,   # deepest level reached in the tree
        "search_runtime": 0.0,    # seconds spent choosing the move
    }


def get_minimax_stats():
    # Let other files (e.g. the AI-vs-AI runner) read the last search's stats
    return Statistics_Minimax


# BOARD HELPERS

def valid_moves(board):
    # A column is playable if its top cell is empty.
    # Columns come back in COLUMN_ORDER (centre first), not left to right.
    return [c for c in COLUMN_ORDER if board[0][c] == EMPTY]


def next_open_row(board, col):
    # Lowest empty row in the column (pieces fall to the bottom).
    # Row 0 is the top, so we scan from the bottom row (Rows - 1) upward.
    for r in range(Rows - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None  # column is full


def drop_piece(board, col, player):
    # Return a NEW board with the player's piece dropped into col.
    # We copy instead of editing `board` because the search tries thousands of
    # imaginary moves; changing the original would corrupt the real game.
    child = copy.deepcopy(board)
    child[next_open_row(board, col)][col] = player
    return child


def winner(board):
    # Return 0 or 1 if that player has four in a row, otherwise None.
    # For every non-empty cell, look for 4 in a row STARTING at that cell in
    # 4 directions. (Checking only right/down/diagonals is enough: a line going
    # left is found when we start from its leftmost cell instead.)
    for r in range(Rows):
        for c in range(Cols):
            p = board[r][c]
            if p == EMPTY:
                continue
            # horizontal: this cell and the 3 to its right
            if c + 3 < Cols and board[r][c+1] == p and board[r][c+2] == p and board[r][c+3] == p:
                return p
            # vertical: this cell and the 3 below it
            if r + 3 < Rows and board[r+1][c] == p and board[r+2][c] == p and board[r+3][c] == p:
                return p
            # diagonal (down-right): \ shape
            if r + 3 < Rows and c + 3 < Cols and board[r+1][c+1] == p and board[r+2][c+2] == p and board[r+3][c+3] == p:
                return p
            # diagonal (up-right): / shape
            if r - 3 >= 0 and c + 3 < Cols and board[r-1][c+1] == p and board[r-2][c+2] == p and board[r-3][c+3] == p:
                return p
    return None


def is_full(board):
    # The board is full (a draw, if nobody won) when every top cell is taken
    return all(board[0][c] != EMPTY for c in range(Cols))


# EVALUATION FUNCTION
# Placeholder created.


def score_window(window, player):
    # Score one group of 4 cells from `player`'s point of view.
    # Weights match the alpha-beta agent's get_utility_piece so the
    # two searches can be compared fairly.
    opponent = player ^ 1          # ^ 1 flips 0 <-> 1
    mine = window.count(player)    # how many of my pieces are in the window
    theirs = window.count(opponent)

    if mine > 0 and theirs > 0:
        return 0  # blocked window: nobody can win here
    # Only my pieces (plus empties): the more I have, the better
    if mine == 4:
        return WIN_SCORE
    if mine == 3:
        return 50
    if mine == 2:
        return 10
    if mine == 1:
        return 2
    # Only the opponent's pieces: same scores, but negative
    if theirs == 4:
        return -WIN_SCORE
    if theirs == 3:
        return -50
    if theirs == 2:
        return -10
    if theirs == 1:
        return -2
    return 0  # all 4 cells empty


def evaluate(board, player):
    # Heuristic value of a non-terminal board for `player`:
    # the sum of score_window() over EVERY possible window on the board
    # (24 horizontal + 21 vertical + 12 + 12 diagonal = 69 windows),
    # plus a small bonus for controlling the centre column.
    score = 0

    # Centre column control: centre pieces belong to the most windows
    centre = [board[r][Cols // 2] for r in range(Rows)]  # Cols // 2 = column 3
    score += 3 * centre.count(player)
    score -= 3 * centre.count(player ^ 1)

    # horizontal windows: 6 rows x 4 starting columns
    for r in range(Rows):
        for c in range(Cols - 3):
            score += score_window([board[r][c+i] for i in range(4)], player)
    # vertical windows: 3 starting rows x 7 columns
    for r in range(Rows - 3):
        for c in range(Cols):
            score += score_window([board[r+i][c] for i in range(4)], player)
    # diagonal (down-right) windows: \ shape
    for r in range(Rows - 3):
        for c in range(Cols - 3):
            score += score_window([board[r+i][c+i] for i in range(4)], player)
    # diagonal (up-right) windows: / shape
    for r in range(3, Rows):
        for c in range(Cols - 3):
            score += score_window([board[r-i][c+i] for i in range(4)], player)

    return score


#MINIMAX ALGORITHM

def minimax(board, depth, max_depth, to_move, player):
    # Return the minimax value of `board` for `player`.
    #   depth     - how many plies below the root this node is
    #   max_depth - stop looking ahead once depth reaches this
    #   to_move   - whose turn it is on this board
    #   player    - the agent we are choosing a move for (the MAX player)
    #
    # This function is RECURSIVE: it calls itself on every child board,
    # one level deeper each time, until it hits a stopping case below.

    # Record stats: one more board looked at, and how deep we've gone
    Statistics_Minimax["nodes_visited"] += 1
    if depth > Statistics_Minimax["max_depth_reached"]:
        Statistics_Minimax["max_depth_reached"] = depth

    # STOPPING CASE 1 - Terminal states: someone won, or the board is full (draw)
    won = winner(board)
    if won == player:
        # Win: a win sooner (smaller depth) scores higher
        return WIN_SCORE - depth
    if won is not None:
        # Loss: a loss later (bigger depth) scores higher (less bad)
        return -WIN_SCORE + depth
    if is_full(board):
        return 0  # draw

    # STOPPING CASE 2 - Depth limit reached: estimate with the heuristic
    if depth == max_depth:
        return evaluate(board, player)

    # RECURSIVE CASE - try every move and combine the children's scores
    if to_move == player:
        # MAX node: the agent picks the best child
        best = -math.inf  # start lower than any real score
        for col in valid_moves(board):
            # Play the move, then let the OTHER player (to_move ^ 1) respond
            value = minimax(drop_piece(board, col, to_move), depth + 1, max_depth, to_move ^ 1, player)
            best = max(best, value)
        return best
    else:
        # MIN node: the opponent picks the worst child for the agent
        best = math.inf  # start higher than any real score
        for col in valid_moves(board):
            value = minimax(drop_piece(board, col, to_move), depth + 1, max_depth, to_move ^ 1, player)
            best = min(best, value)
        return best


def choose_move_minimax(board, player, depth=DEFAULT_DEPTH):
    # Return the best column for `player`, or None if the game is already over.
    # This is the ROOT of the search tree: it is like a MAX node, but it
    # remembers WHICH column gave the best score, not just the score.
    global Statistics_Minimax          # we replace the module-level dict
    Statistics_Minimax = new_minimax_stats()
    start_time = time.perf_counter()   # start the timer

    # No move to make if someone already won or the board is full
    if winner(board) is not None or is_full(board):
        return None

    best_value = -math.inf
    best_col = None
    for col in valid_moves(board):
        # We just played `col`, so this child is 1 level deep and it is
        # the opponent's turn (player ^ 1) next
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
    # Agents in this project pass whole boards around, not column numbers,
    # so this wrapper turns the chosen column into the resulting board.
    col = choose_move_minimax(board, player, depth)
    if col is None:
        return copy.deepcopy(board)
    return drop_piece(board, col, player)


# HUMAN vs MINIMAX (pygame window)

# Which colour each player's pieces are drawn in
PIECE_COLOURS = {0: YELLOW, 1: RED}


def draw_board(board, screen, SQAIZE, RADIUS):
    # Draw the whole board. SQAIZE is the size of one cell in pixels.
    # The top row of the window (height SQAIZE) is left free for the
    # "hovering" piece, which is why every y position adds + SQAIZE.
    for c in range(Cols):
        for r in range(Rows):
            # blue square for the cell
            pygame.draw.rect(screen, BLUE, (c*SQAIZE, r*SQAIZE+SQAIZE, SQAIZE, SQAIZE))
            # circle in the middle: yellow/red for a piece, black if empty
            colour = PIECE_COLOURS.get(board[r][c], BLACK)
            pygame.draw.circle(screen, colour, (int(c*SQAIZE+SQAIZE/2), int(r*SQAIZE+SQAIZE+SQAIZE/2)), RADIUS)
    pygame.display.update()  # show what we just drew


def game_driver(screen, SQAIZE, width, RADIUS, depth=DEFAULT_DEPTH, human=0):
    # Human (player `human`) vs minimax. Player 0 always moves first.
    # human=0 -> you go first (yellow); human=1 -> minimax goes first.
    board = Board.create_board()
    ai = human ^ 1     # the AI is whichever player the human isn't
    turn = 0           # player 0 starts
    draw_board(board, screen, SQAIZE, RADIUS)

    # Keep playing until someone wins or the board fills up
    while winner(board) is None and not is_full(board):
        if turn == ai:
            # AI's turn: run the search and play its move
            board = move_board_minimax(board, ai, depth)
            stats = get_minimax_stats()
            print("Minimax (depth", depth, ") nodes:", stats["nodes_visited"],
                  "time: %.3fs" % stats["search_runtime"])
            draw_board(board, screen, SQAIZE, RADIUS)
            turn ^= 1   # switch turns (0 <-> 1)
            continue

        # Human's turn: handle mouse/window events from pygame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # window closed
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                # draw the piece hovering above the board, following the mouse
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))
                pygame.draw.circle(screen, PIECE_COLOURS[human], (event.pos[0], int(SQAIZE/2)), RADIUS)
                pygame.display.update()
            if event.type == pygame.MOUSEBUTTONDOWN:
                # turn the mouse's x position into a column number
                col = int(math.floor(event.pos[0] / SQAIZE))
                # only accept the click if that column isn't full
                if 0 <= col < Cols and board[0][col] == EMPTY:
                    board = drop_piece(board, col, human)
                    pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))  # clear hover piece
                    draw_board(board, screen, SQAIZE, RADIUS)
                    turn ^= 1
                    break  # stop reading events; it's the AI's turn now

    # Game over: report the result
    result = winner(board)
    if result is None:
        print("DRAW!")
    elif result == human:
        print("You win!")
    else:
        print("Minimax wins!")
    pygame.time.wait(3000)  # leave the final board on screen for 3 seconds


def main():
    # Set up the pygame window and start a human vs minimax game
    pygame.init()
    SQAIZE = 100                    # each cell is 100x100 pixels
    width = Cols * SQAIZE
    height = (Rows + 1) * SQAIZE    # +1 row at the top for the hovering piece
    RADIUS = int(SQAIZE/2 - 3)      # pieces are slightly smaller than a cell
    screen = pygame.display.set_mode((width, height))
    pygame.display.update()
    game_driver(screen, SQAIZE, width, RADIUS)


# Only start the game when this file is run directly (py Connect4Minimax.py),
# not when another file imports it (e.g. the AI-vs-AI runner).
if __name__ == '__main__':
    main()
