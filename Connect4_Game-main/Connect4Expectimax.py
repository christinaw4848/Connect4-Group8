"""
This is the Expectimax file that contains the implementation of the Expectimax algorithm for the Connect 4 game. 
It functions to perform the Expectimax search, choose the best move, and evaluate the board state.

It uses a dataset from: https://archive.ics.uci.edu/dataset/26/connect+4 , to improve the evaluation of board states at a depth of 8 plies.
Uses the standard evaluation function from Connect4Eval.py to evaluate the board state.

"""
#Necessary imports
import time
import math

#import other files
import TreeNode
import Board
from Connect4Eval import evaluate

#Board rows + cols
Cols = 7
Rows = 6

# dataset lookup (skipped if the package/internet is unavailable)
try:
    from ucimlrepo import fetch_ucirepo

    # fetch dataset from https://archive.ics.uci.edu/dataset/26/connect+4
    connect_4 = fetch_ucirepo(id=26)

    # data (as pandas dataframes)
    X = connect_4.data.features
    y = connect_4.data.targets

    DATASET_AVAILABLE = True
except Exception:
    X = None
    y = None
    DATASET_AVAILABLE = False

DATASET_LOOKUP = None

#STATISTICS PER AGENT
Statistics_EXP ={}

#setter for statistics
def set_exp_stats():
    #dictionary to keep track of stats in every run (for Json later)
    stats = {
        "search_runtime": 0.0
    }

    return stats

#getter for statistics
def get_exp_stats():
    return Statistics_EXP

# expectimax implementation
AI_PLAYER = 0
OPPONENT = 1
SEARCH_DEPTH = 2

# Determine which player is maximizing and which is minimizing
MAX_PLAYER = AI_PLAYER
MIN_PLAYER = OPPONENT
FIRST_PLAYER = OPPONENT

# ******** EXPECTIMAX ALGORITHM **********

# function to return the board with the best move for the AI player using expectimax
def move_board_expectimax (board,max_player,depth):

    #set all the global variables for the expectimax search
    set_player_opponent(max_player)
    set_max_depth(depth)

    #set the exp stats
    global Statistics_EXP 
    Statistics_EXP  = set_exp_stats()

    #Set a counter for move time
    start_time = time.perf_counter()

    #game ended, just return root
    root = TreeNode.TreeNode(board, None, max_player)
    if (Board.check_win_draw(board) != 2 or not root.Poss_Child):
        return root.state

    best_child = root.Poss_Child[0]
    best_value = -math.inf
    for child_board in root.Poss_Child:
        child = TreeNode.TreeNode(child_board, root, MIN_PLAYER)
        value = expectimax(child, child_board, depth - 1)
        if (value > best_value):
            best_value = value
            best_child = child_board

    #before returning move, keep track of searching runtime (how long it took to make the move)
    Statistics_EXP["search_runtime"] = (time.perf_counter() - start_time)
    
    return TreeNode.TreeNode(best_child, root, max_player).state

#setter for the player and opponent (minimizing and maximizing player)
def set_player_opponent(player):
     global AI_PLAYER,OPPONENT
     AI_PLAYER = player
     OPPONENT = player ^ 1
     global MAX_PLAYER,MIN_PLAYER
     MAX_PLAYER = AI_PLAYER
     MIN_PLAYER = OPPONENT

#setter for the search depth
def set_max_depth(depth):
     global SEARCH_DEPTH
     SEARCH_DEPTH = depth

#function to perform the expectimax algorithm + get best move
def expectimax(node, board, depth = SEARCH_DEPTH):

    #check if win/lose/draw and reward accordingly
    winner = Board.check_win_draw(board)
    if winner == MAX_PLAYER:
        return 100000
    if winner == MIN_PLAYER:
        return -100000
    if winner == 3:
        return 0
    if (depth == 0):
        return evaluation_function(board, MAX_PLAYER)

    if node.turn == MAX_PLAYER:
        best_value = -math.inf
        for child in node.Poss_Child:
            child_node = TreeNode.TreeNode(child, node, MIN_PLAYER)
            value = expectimax(child_node, child, depth - 1)
            best_value = max(best_value, value)
        return best_value

    total_value = 0
    for child in node.Poss_Child:
        child_node = TreeNode.TreeNode(child, node, MAX_PLAYER)
        value = expectimax(child_node, child, depth - 1)
        total_value += value
    return total_value / len(node.Poss_Child) if node.Poss_Child else 0

#function to get # of plys
def plys(board):
    return sum(1 for row in board for cell in row if cell != 2)

# Creates a lookup dictionary for dataset positions and corresponding outcomes
def get_dataset_lookup():
    global DATASET_LOOKUP

    if DATASET_LOOKUP is None:
        DATASET_LOOKUP = {}
        outcomes = y.iloc[:, 0]

        for position, outcome in zip(X.itertuples(index=False, name=None), outcomes):
            DATASET_LOOKUP[tuple(str(value).lower() for value in position)] = str(outcome).lower()

    return DATASET_LOOKUP

# Converts board state to dataset key for lookup
def board_to_dataset_key(board, first_player):
    position = []

    for col in range(Cols):
        for uci_row in range(1, Rows + 1):
            piece = board[Rows - uci_row][col]

            if piece == 2:
                position.append("b")
            elif piece == first_player:
                position.append("x")
            else:
                position.append("o")

    return tuple(position)

# Start of evaluation function components
def evaluation_function(board, turn=MAX_PLAYER):
    winner = Board.check_win_draw(board)
    if winner == MAX_PLAYER:
        return 100000
    if winner == MIN_PLAYER:
        return -100000

    if plys(board) == 8 and DATASET_AVAILABLE:
        # print("Checking dataset for board state...")
        key = board_to_dataset_key(board, FIRST_PLAYER)
        outcome = get_dataset_lookup().get(key)

        if outcome is not None:
            first_player_is_max = FIRST_PLAYER == MAX_PLAYER

            if outcome == "win":
                return 100000 if first_player_is_max else -100000
            if outcome == "loss":
                return -100000 if first_player_is_max else 100000
            if outcome == "draw":
                return 0

    return evaluate(board, turn)
