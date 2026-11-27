#Necessary imports
import copy
import time
from math import inf
import Board

#MAX DEPTH LIMIT
Depth_Limit = 4

#PLAYER 1 OR PLAYER 2
Alpha_Beta_Player = -1
Opponent = -1

#STATISTICS PER AGENT
Statistics_Alpha_Beta ={}

# ******** ALPHA BETA ALGORITHM **********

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

def set_player_opponent(player):
     global Alpha_Beta_Player, Opponent
     Alpha_Beta_Player = player
     Opponent = (Alpha_Beta_Player+1)%2

def set_max_depth(depth):
     global Depth_Limit
     Depth_Limit = depth



def alpha_beta(node, depth, alpha, beta):

    # There is no leaf node! Only min and max. A "leaf" is when a win or a loss happens or tie or when max depth is reached

    #Keep track of statistics (+1 for every node visited)
    Statistics_Alpha_Beta["nodes_visited"] += 1
    #Keep track of statistics (CURRENT max depth reached, not necessisarily max depth)
    if Statistics_Alpha_Beta["max_depth_reached"] < depth:
        Statistics_Alpha_Beta["max_depth_reached"] = depth
    

    #Check if anyone has one, if tie, or if keep going
    check_terminal = Board.final_move_better(node.board)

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
        return evaluation_board(node.board,node.turn)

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
    check_end = Board.final_move_better(board)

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

        #return the best move for Alpha-Beta is make!     
        return col_best_move
    return None
     
# Need to get the children (build the tree before exploring)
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
    best_move_row = Board.get_next_open_row(new_board, best_move_column)

    # play the best move (i.e. put the piece in the best place in the new board)
    new_board[best_move_row][best_move_column] = player

    # return board for MCTS
    return new_board

# ******** EVALUATION FUNCTION **********

# Function to return the utility of the given board
def evaluation_board(board,turn):
    return (evaluate_horizontal(board,turn) + evaluate_vertical(board,turn)  + evaluate_diagonal(board,turn)  + evaluate_reverse_diagonal(board,turn) )

# Evaluate all horizontal combinations for utility
def evaluate_horizontal(board,turn):

    #current score = horizontal utility 
    curr_score = 0

    #go through the full board
    for r in range(Board.Rows):
        for c in range(Board.Cols-3):

            #keep track of # player pieces 
            player_count = 0

            #keep track of # opponent pieces 
            opponent_count = 0

            #keep track of empty positions for potential moves
            empty_positions = []

            for i in range(4):

                #Sum the number of AI player pieces in one horizontal row
                if board[r][c+i] == Alpha_Beta_Player:
                    player_count+=1
                #Sum the number of opponent pieces in one horizontal row
                elif board[r][c+i] == Opponent:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r,c+i))
            
            #get the horizontal utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn, empty_positions,player_count,opponent_count)
            curr_score += get_utility_blocking(board, turn, empty_positions,player_count,opponent_count)

    #return horizontal utility!
    return curr_score

# Evaluate all vertical combinations for utility
def evaluate_vertical(board,turn):

    #current score = vertical utility 
    curr_score = 0

    #go through the full board
    for r in range(Board.Rows-3):
        for c in range(Board.Cols):

            #keep track of # player pieces 
            player_count = 0
            
            #keep track of # opponent pieces 
            opponent_count = 0
            
            #keep track of empty positions for potential moves
            empty_positions = []
                        
            for i in range(4):

                #Sum the number of AI player pieces in one vertical column
                if board[r+i][c] == Alpha_Beta_Player:
                    player_count+=1
                #Sum the number of opponent pieces in one vertical column
                elif board[r+i][c] == Opponent:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r+i,c))
            
            #get the vertical utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn,empty_positions,player_count,opponent_count)
            curr_score += get_utility_blocking(board, turn,empty_positions,player_count,opponent_count)

    #return vertical utility!
    return curr_score          

# Evaluate all diagonal combinations for utility
def evaluate_diagonal(board,turn):

    #current score = diagonal utility 
    curr_score = 0
    
    #go through the full board
    for r in range(Board.Rows-3):
        for c in range(Board.Cols-3):
            

            #keep track of # player pieces 
            player_count = 0
            
            #keep track of # opponent pieces 
            opponent_count = 0
            
            #keep track of empty positions for potential moves
            empty_positions = []

            
            for i in range(4):
            
                #Sum the number of AI player pieces in one diagonal
                if board[r+i][c+i] == Alpha_Beta_Player:
                    player_count+=1
                #Sum the number of opponent pieces in one diagonal
                elif board[r+i][c+i] == Opponent:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r+i,c+i))
            
            #get the diagonal utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn,empty_positions,player_count,opponent_count)
            curr_score += get_utility_blocking(board, turn,empty_positions,player_count,opponent_count)


    #return diagonal utility!
    return curr_score        

# Evaluate all reverse diagonal combinations for utility
def evaluate_reverse_diagonal(board,turn):
    
    #current score = reverse diagonal utility 
    curr_score = 0

    #go through the full board
    for r in range(3, Board.Rows):
        for c in range(Board.Cols-3):

            #keep track of # player pieces 
            player_count = 0
            
            #keep track of # opponent pieces 
            opponent_count = 0
            
            #keep track of empty positions for potential moves
            empty_positions = []

            for i in range(4):
            
                #Sum the number of AI player pieces in one reverse diagonal
                if board[r-i][c+i] == Alpha_Beta_Player:
                    player_count+=1
                #Sum the number of opponent pieces in one reverse diagonal
                elif board[r-i][c+i] == Opponent:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r-i,c+i))

            #get the reverse diagonal utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn,empty_positions,player_count,opponent_count)
            curr_score += get_utility_blocking(board, turn, empty_positions,player_count,opponent_count)

    #return reverse diagonal utility!
    return curr_score  

# Shared helper function to calculate utility based on oppurtunity to win
# If 4 pieces belong to player +10,0000, 4 to opponet -10,0000(someone has won)
# If 3 pieces player +50, opponent -50 (rest empty)
# If 2 pieces player +10, opponent -10 (rest empty)
# If 1 piece player +2, opponent -2 (rest empty)
def get_utility_piece(player_count, opponent_count):
    curr_score = 0

    #If there are 4 player pieces out of 4, we win! (+1000)
    if (player_count == 4 and opponent_count == 0):
        curr_score+= 100000
    
    #If there are 3 player pieces out of 4, we need one more piece to win (+50)
    elif(player_count == 3 and opponent_count == 0):
        curr_score+= 50
    
    #If there are 2 player pieces out of 4, we have potential to win (+10)
    elif(player_count == 2 and opponent_count == 0):
        curr_score+= 10
    
    #If there is 1 player piece out of 4, we have potential to win (+2)
    elif(player_count == 1 and opponent_count == 0):
        curr_score+= 2
    
    #If there is 1 opponent piece out of 4, opponent has potential to win (-2)
    elif(player_count == 0 and opponent_count == 1):
        curr_score+= -2
    
    #If there are 2 opponent pieces out of 4, opponent has potential to win (-10)
    elif(player_count == 0 and opponent_count == 2):
        curr_score+= -10
    
    #If there are 3 opponent pieces out of 4, opponent needs one more piece to win (-50)
    elif(player_count == 0 and opponent_count == 3):
        curr_score+= -50
    
    #If there are 4 opponent pieces out of 4, opponent has won (-1000)
    elif(player_count == 0 and opponent_count == 4):
        curr_score+= -100000

    
    return curr_score 

#is it accessible cause availability exisits
def get_utility_availability(board, turn, empty_positions, player_count, opponent_count):
    #current score = availability utility
    curr_score = 0
    availability_bonus = 0

    #Only give one reward!
    bonus_added = False

    #Check whether the player or the opponent need the empty position
    if player_count > 0 and opponent_count == 0:
        availability_bonus += 30
    elif opponent_count >0 and player_count == 0:
        #you should playe there
        #availability_bonus += -30
        availability_bonus += 30


    #for each empty spot
    for (row,col) in empty_positions:

        #get the next available move in the given column (where empty spot was found)
        next_available_row = Board.get_next_open_row(board,col)

        #Calculate how many moves until the given move can be performed
        moves_until_open = next_available_row - row

        #Find out who makes the next move
        curr_turn = -1

        #If the move is even, it is the current player's turn
        if((moves_until_open)%2 ==0):
            curr_turn = turn
        #odd? next player's turn
        else:
            curr_turn = Board.get_turn(turn)

        #If its current Player turn and no bonus has been added
        if (curr_turn == Alpha_Beta_Player and not bonus_added):
            #set marker to true (only one added bonus)
            bonus_added = True
            #add bonus based on moves until open
            #If moves until open is 0 (immediate move) then the full bonus is given
            curr_score += availability_bonus/(moves_until_open+1)

    #return availability
    return curr_score
        
#is it accessible cause availability exisits
def get_utility_blocking(board, turn, empty_positions,player_count,opponent_count):
    
    #current score = blocking utility
    curr_score = 0

    #for each empty spot
    for (row,col) in empty_positions:

        #get the next available move in the given column (where empty spot was found)
        next_available_row = Board.get_next_open_row(board,col)

        #Calculate how many moves until the given move can be performed
        moves_until_open = next_available_row - row

        #Find out who makes the next move
        curr_turn = -1

        #If the move is even, it is the current player's turn
        if((moves_until_open)%2 ==0):
            curr_turn = turn
        #odd? next player's turn
        else:
            curr_turn = Board.get_turn(turn)

        #If the opponent has the oppurtunity to win...
        if (opponent_count == 3 and player_count ==0 ):

            #If we can access first, full points for blocking
            if (curr_turn == Alpha_Beta_Player):
                curr_score += 100
            else:
                #opponent gets to go first (uh oh)
                curr_score += -100

    #return blocking score
    return curr_score


# ******** MAIN **********

def main():
    print("ayoooooo")

if __name__ == '__main__':
    main()
