"""
This is the shared evaluation function for Alpha-Beta, Minimax, Expectimax, and Q-Learning (Shaped rewards) for a Connect 4 game.
Includes an older evaluation function and a newer evaluation function.

New evaluation function: scores a board from `player`'s perspective using window-based heuristics.
    - Pros: more efficient, considers center advantage, simpler
    - Cons: does not have gravity or explicit blocking
Old evaluation function: scores a board from `player`'s perspective using horizontal, vertical, diagonal, and reverse diagonal heuristics.
    - Pros: considers gravity and explicit blocking, more intentional
    - Cons: computationally expensive, more complex, does not consider center advantage

"""


#import the board
import Board

#score for winning (4 in a row)
WIN_SCORE = 100000

# ******** NEW EVALUATION FUNCTION **********

#score a window of 4 cells from `player`'s perspective
def score_window(window, player):

    #get the opponent's player number (0 or 1)
    opponent = player ^ 1

    #count the number of pieces for the player and the opponent in the window
    mine = window.count(player)
    theirs = window.count(opponent)

    #return a score based on the number of pieces for the player and the opponent in the window
    if mine > 0 and theirs > 0:
        return 0  # blocked window: nobody can win here
    if mine == 4:
        return WIN_SCORE # we win!
    if mine == 3:
        return 50 # three pieces (one away from winning)
    if mine == 2:
        return 10 # two pieces (two away from winning)
    if mine == 1:
        return 2 # one piece (three away from winning)
    if theirs == 4:
        return -WIN_SCORE # we lose
    if theirs == 3:
        return -50 # three opponent pieces (one away from losing)
    if theirs == 2:
        return -10 # two opponent pieces (two away from losing)
    if theirs == 1:
        return -2 # one opponent piece (three away from losing)
    return 0  # all 4 cells empty

#score a board from `player`'s perspective
def evaluate(board, player):
    #value of a non-terminal board for `player`.
    score = 0

    #center column advantage: center pieces belong to the most windows
    centre = [board[r][Board.Cols // 2] for r in range(Board.Rows)]
    score += 3 * centre.count(player)
    score -= 3 * centre.count(player ^ 1)

    # Check horizontal windows
    for r in range(Board.Rows):
        for c in range(Board.Cols - 3):
            score += score_window([board[r][c+i] for i in range(4)], player)
    # Check vertical windows
    for r in range(Board.Rows - 3):
        for c in range(Board.Cols):
            score += score_window([board[r+i][c] for i in range(4)], player)
    # Check diagonal windows
    for r in range(Board.Rows - 3):
        for c in range(Board.Cols - 3):
            score += score_window([board[r+i][c+i] for i in range(4)], player)
    # Check reverse diagonal windows
    for r in range(3, Board.Rows):
        for c in range(Board.Cols - 3):
            score += score_window([board[r-i][c+i] for i in range(4)], player)

    return score

# ******** OLD EVALUATION FUNCTION **********

# Function to return the utility of the given board
def evaluation_board(board,turn,player):
    return (evaluate_horizontal(board,turn,player) + evaluate_vertical(board,turn,player)  + evaluate_diagonal(board,turn,player)  + evaluate_reverse_diagonal(board,turn,player) )

# Evaluate all horizontal combinations for utility
def evaluate_horizontal(board,turn,player):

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
                if board[r][c+i] == player:
                    player_count+=1
                #Sum the number of opponent pieces in one horizontal row
                elif board[r][c+i] == player^1:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r,c+i))
            
            #get the horizontal utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn, empty_positions,player_count,opponent_count,player)
            curr_score += get_utility_blocking(board, turn, empty_positions,player_count,opponent_count,player)

    #return horizontal utility!
    return curr_score

# Evaluate all vertical combinations for utility
def evaluate_vertical(board,turn,player):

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
                if board[r+i][c] == player:
                    player_count+=1
                #Sum the number of opponent pieces in one vertical column
                elif board[r+i][c] == player^1:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r+i,c))
            
            #get the vertical utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn,empty_positions,player_count,opponent_count,player)
            curr_score += get_utility_blocking(board, turn,empty_positions,player_count,opponent_count,player)

    #return vertical utility!
    return curr_score          

# Evaluate all diagonal combinations for utility
def evaluate_diagonal(board,turn,player):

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
                if board[r+i][c+i] == player:
                    player_count+=1
                #Sum the number of opponent pieces in one diagonal
                elif board[r+i][c+i] == player^1:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r+i,c+i))
            
            #get the diagonal utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn,empty_positions,player_count,opponent_count,player)
            curr_score += get_utility_blocking(board, turn,empty_positions,player_count,opponent_count,player)


    #return diagonal utility!
    return curr_score        

# Evaluate all reverse diagonal combinations for utility
def evaluate_reverse_diagonal(board,turn,player):
    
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
                if board[r-i][c+i] == player:
                    player_count+=1
                #Sum the number of opponent pieces in one reverse diagonal
                elif board[r-i][c+i] == player^1:
                    opponent_count+=1
                #Keep track of empty positions for availability
                else:
                    empty_positions.append((r-i,c+i))

            #get the reverse diagonal utility
            curr_score += get_utility_piece(player_count,opponent_count)
            curr_score += get_utility_availability(board, turn,empty_positions,player_count,opponent_count,player)
            curr_score += get_utility_blocking(board, turn, empty_positions,player_count,opponent_count,player)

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
def get_utility_availability(board, turn, empty_positions, player_count, opponent_count,player):
    #current score = availability utility
    curr_score = 0
    availability_bonus = 0

    #Only give one reward!
    bonus_added = False

    #Check whether the player or the opponent need the empty position
    if player_count > 0 and opponent_count == 0:
        availability_bonus += 30
    elif opponent_count >0 and player_count == 0:
        #you should play there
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
        if (curr_turn == player and not bonus_added):
            #set marker to true (only one added bonus)
            bonus_added = True
            #add bonus based on moves until open
            #If moves until open is 0 (immediate move) then the full bonus is given
            curr_score += availability_bonus/(moves_until_open+1)

    #return availability
    return curr_score
        
#is it accessible cause availability exisits
def get_utility_blocking(board, turn, empty_positions,player_count,opponent_count,player):
    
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
            if (curr_turn == player):
                curr_score += 100
            else:
                #opponent gets to go first (uh oh)
                curr_score += -100

    #return blocking score
    return curr_score
