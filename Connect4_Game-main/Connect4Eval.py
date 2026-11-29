# Shared evaluation function for Alpha-Beta, Minimax, and Expectimax.
# Scores a board from `player`'s perspective using window-based heuristics.
# All three agents now import from here so they use identical heuristics.

import Board

WIN_SCORE = 100000

def score_window(window, player):
    """Score one group of 4 cells from `player`'s point of view."""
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
    return 0  # all 4 cells empty

def evaluate(board, player):
    """Heuristic value of a non-terminal board for `player`."""
    score = 0

    # Centre column control: centre pieces belong to the most windows
    centre = [board[r][Board.Cols // 2] for r in range(Board.Rows)]
    score += 3 * centre.count(player)
    score -= 3 * centre.count(player ^ 1)

    # Horizontal windows: 6 rows x 4 starting columns
    for r in range(Board.Rows):
        for c in range(Board.Cols - 3):
            score += score_window([board[r][c+i] for i in range(4)], player)
    # Vertical windows: 3 starting rows x 7 columns
    for r in range(Board.Rows - 3):
        for c in range(Board.Cols):
            score += score_window([board[r+i][c] for i in range(4)], player)
    # Diagonal (down-right) windows
    for r in range(Board.Rows - 3):
        for c in range(Board.Cols - 3):
            score += score_window([board[r+i][c+i] for i in range(4)], player)
    # Diagonal (up-right) windows
    for r in range(3, Board.Rows):
        for c in range(Board.Cols - 3):
            score += score_window([board[r-i][c+i] for i in range(4)], player)

    return score