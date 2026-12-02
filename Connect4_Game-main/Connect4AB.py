"""
This is the alpha-beta file that contains the implementation of the alpha-beta pruning algorithm for the Connect 4 game. 
It functions to perform the alpha-beta search, choose the best move, and evaluate the board state.

It includes a personalized version of the TreeNode class, which represents each node in the game tree.
Uses the standard evaluation function from Connect4Eval.py to evaluate the board state.

"""

#Necessary imports
import copy
import time
from math import inf
import Board
from Connect4Eval import evaluate

#MAX DEPTH LIMIT
Depth_Limit = 4

#PLAYER 1 OR PLAYER 2
Alpha_Beta_Player = -1
Opponent = -1

#STATISTICS PER AGENT
Statistics_Alpha_Beta ={}


# TreeNode class to represent each node in the game tree (node = board state)
class TreeNode:
    # Constructor to initialize a TreeNode with its state, parent, turn, and level
    def __init__(self, parent, turn, board, column):
   
        #Is it a parent node or a child node?
        self.parent = parent
        self.children = []

        #Whose turn is it? (0 for player 1, 1 for player 2)
        # Also determines if MIN or MAX (opponent = min, curr_player = max)
        self.turn = turn

        #What is the current state of the board?
        self.board = board

        # Column used to reach node
        self.column = column

#setter for statistics
def set_alpha_beta_stats():
    #dictionary to keep track of stats in every run (for Json later)
    #only runtime was used in the final report, but other stats were kept for analysis
    stats = {
        "nodes_visited": 0,
        "pruned_nodes": 0,
        "cutoffs": 0,
        "max_depth_reached": 0,
        "search_runtime": 0.0
    }

    return stats

#getter for statistics
def get_alpha_beta_stats():
    return Statistics_Alpha_Beta

#setters for player and opponent
def set_player_opponent(player):
     global Alpha_Beta_Player, Opponent
     Alpha_Beta_Player = player
     Opponent = (Alpha_Beta_Player+1)%2

#setter for max depth
def set_max_depth(depth):
     global Depth_Limit
     Depth_Limit = depth

# ******** ALPHA BETA ALGORITHM **********

#the alpha-beta pruning algorithm implementation
def alpha_beta(node, depth, alpha, beta):

    # There is no leaf node! Only min and max. A "leaf" is when a win or a loss happens or tie or when max depth is reached

    #Keep track of statistics (+1 for every node visited)
    Statistics_Alpha_Beta["nodes_visited"] += 1
    #Keep track of statistics (CURRENT max depth reached, not necessisarily max depth)
    if Statistics_Alpha_Beta["max_depth_reached"] < depth:
        Statistics_Alpha_Beta["max_depth_reached"] = depth
    
    #Check if anyone has one, if tie, or if keep going
    check_terminal = Board.check_win_draw(node.board)

    #Check if game has been won by player
    if check_terminal == Alpha_Beta_Player:
        #Encourage going faster by subtracting depth
        return 100000-depth
    #Check if game has been won by opponent
    elif check_terminal == (Opponent):
        #Encourage going faster by subtracting depth
        return -100000+depth
    #Check if game is a tie
    elif check_terminal == 3:
        return 0

    #if the depth-limit has been reached (but no end-game state)
    if depth == Depth_Limit:
        return evaluate(node.board, Alpha_Beta_Player)

    #reset max and min values (default placeholders)
    currMax = -inf
    currMin = +inf
    
    #Game hasn't ended, so get the children for the node
    get_children(node)

    #is it a MAX node? (Player turn)
    if node.turn == Alpha_Beta_Player:

        #search each of its children
        for child in node.children:

            #Retrieve the highest value from the children nodes (store as current child value)
            currChild = alpha_beta(child,depth+1,alpha,beta)

            #If the current child value is higher than the current max child value
            if (currMax < currChild):
                #set the current child value to the new max
                currMax = currChild

            #If the highest child node is better than the current alpha
            if alpha < currMax:
                #set the alpha to the value of the highest node
                alpha = currMax


            #if alpha is greater than or equal to beta (a>=b) then CUTOFF
            if alpha >= beta:

                #Increase num of cutoffs for stats
                Statistics_Alpha_Beta["cutoffs"] += 1
                #Get num of pruned nodes for stats
                Statistics_Alpha_Beta["pruned_nodes"] += (len(node.children) - node.children.index(child) - 1)

                #return the largest value for MAX (fail-soft returns)
                return currMax

        #return the current highest child value
        return currMax

    #is it a MIN node? (Opponent turn)
    if node.turn == Opponent:

        #search each of its children 
        for child in node.children:

            #Retrieve the smallest value from the children nodes (store as current child value)
            currChild = alpha_beta(child,depth+1,alpha,beta)

            #If the current child value is smaller than the current min child value
            if (currMin > currChild):
                #set the current child value to the new min
                currMin = currChild

            #If the smallest child node is better than the current beta
            if beta > currMin:
                #set the beta to the value of the smallest node
                beta = currMin


            #if alpha is greater than or equal to beta (a>=b) then CUTOFF
            if alpha >= beta:

                #Increase num of cutoffs for stats
                Statistics_Alpha_Beta["cutoffs"] += 1
                #Get num of pruned nodes for stats
                Statistics_Alpha_Beta["pruned_nodes"] += (len(node.children) - node.children.index(child) - 1)

                #return the smallest value for MIN (fail-soft returns)
                return currMin

        #return the current smallest child value
        return currMin

#this is the function that will be called to implement alpha-beta
def choose_move_alpha_beta(board,player):

    #Set the opponent and player
    set_player_opponent(player)

    #set the alpha beta stats
    global Statistics_Alpha_Beta
    Statistics_Alpha_Beta = set_alpha_beta_stats()

    #Set a counter for move time
    start_time = time.perf_counter()

    #check if game has ended
    check_end = Board.check_win_draw(board)

    #make sure not to return if a tie
    if check_end == 2 :

        #create tree root node (depth = 0)
        root = TreeNode(0,Alpha_Beta_Player,board,0)

        #get immediate children for the root
        get_children(root)

        #variables for holding the best utility, and the best move
        best_utility = -inf
        col_best_move = 0

        #for every child
        for child in root.children:

            #do alpha-beta search using depth 1 (immediate child of the route)
            child_utility = alpha_beta(child,1,best_utility,inf)

            #if a better utility is found...
            if best_utility < child_utility:

                #set that as the new best utility, and save the column in which that move is made
                best_utility = child_utility
                col_best_move= child.column

        #before returning move, keep track of searching runtime (how long it took to make the move)
        Statistics_Alpha_Beta["search_runtime"] = (time.perf_counter() - start_time)

        #return the best move for Alpha-Beta to make!     
        return col_best_move
    return None
     
# function to get the children (build the tree before exploring)
def get_children(parent_node):

    #Get all valid moves
    valid_moves = Board.valid_moves(parent_node.board)

    #For each valid move...
    for move in valid_moves:

        #Make that move and get the reesulting board
        child_board = make_move_child_board(parent_node.board,move,parent_node.turn)

        #Get the next turn (after parent)
        next_turn = Board.get_turn(parent_node.turn)

        #Append child to parent node
        parent_node.children.append(TreeNode(parent_node,next_turn,child_board,move))
        
# Function to return a new child board based on a new move (make move --> make child board based on move)
def make_move_child_board(board, col, turn):

    #Create a deep copy of the board (child board)
    child_board = copy.deepcopy(board)

    #Get the next open row in the given column
    row = Board.get_next_open_row(board, col)

    #If the move is valid, place the player's piece in the child board (Assume move is valid)
    child_board[row][col] = turn

    #Return the child board after making the move
    return child_board

# MCTS uses boards, AlphaBeta uses columns. Standardize: just get the board with the best move.
def move_board_alpha_beta (board,player,depth):

    #Set the max depth
    set_max_depth(depth)

    #find the column for the best move
    best_move_column = choose_move_alpha_beta(board, player)

    # copy the original board to return
    new_board = copy.deepcopy(board)

    # find the next available spot in the column (open row)
    if best_move_column is None:
        return new_board
    best_move_row = Board.get_next_open_row(new_board, best_move_column)

    # play the best move (i.e. put the piece in the best place in the new board)
    new_board[best_move_row][best_move_column] = player

    # return board for MCTS
    return new_board

# Function to return the utility of the given board
def evaluation_board(board,turn):
    return evaluate(board, turn)

