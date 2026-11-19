# For slots in the board, (0) represents player 1, (1) represents player 2, and (2) represents an empty space
# Row 0 is the top of the board, and row 6 is the bottom of the board
# For turns, (0) represents player 1 and (1) represents player 2


#Necessary imports
import copy

#Number of rows and columns in the board
Rows = 6
Cols = 7

#  Function to create an empty board
def create_board():

    #Create the board as a list of lists (board is a 2D array)
    board = []
    board_row = []

    #Initialize all the spots on the board with 2's (empty spaces)
    for c in range(Cols):
        board_row.append(2)
    for r in range(Rows):
        board.append(copy.deepcopy(board_row))

    # return empty board
    return board


# Function to check if the game has been won or is a draw
#  Returns 1 if player has won, 3 if draw, and 2 if still ongoing
def final_move(board, move):

    #Check for horizontal, vertical, and diagonal wins for the given move (player)

    for r in range(Rows):
        for c in range(Cols-3):
            #Check for horizontal win (columns c, c+1, c+2, c+3 in row r)
            if board[r][c] == move and board[r][c+1] == move and board[r][c+2] == move and board[r][c+3] == move:
                return 1

    for r in range(Rows-3):
        for c in range(Cols):
            #Check for vertical win (rows r, r+1, r+2, r+3 in column c)
            if board[r][c] == move and board[r+1][c] == move and board[r+2][c] == move and board[r+3][c] == move:
                return 1

    for r in range(Rows-3):
        for c in range(Cols-3):
            #Check for diagonal win (rows r, r+1, r+2, r+3 in column c, c+1, c+2, c+3)
            if board[r][c] == move and board[r+1][c+1] == move and board[r+2][c+2] == move and board[r+3][c+3] == move:
                return 1

    for r in range(3, Rows):
        for c in range(Cols-3):
            #Check for reverse diagonal win (rows r, r-1, r-2, r-3 in column c, c+1, c+2, c+3)
            if board[r][c] == move and board[r-1][c+1] == move and board[r-2][c+2] == move and board[r-3][c+3] == move:
                return 1

    #Count to keep track of top row pieces
    count = 0

    #Check if the top row is full (if all columns in the top row are not empty)
    for c in range(Cols):
        if board[0][c] != 2:
            count = count + 1
    #If the top row is full, return 3 to indicate a draw
    if count == Cols:
        return 3

    # return 2 if game is still ongoing
    return 2


# Improved: checks who won, if tie, or if still ongoing
#  Returns player (0 or 1) if player won, return opponent (0 or 1) if opponent won, 3 for tie, 2 if still ongoing
def final_move_better(board, player):

    #opponent
    opponent = (player+1)%2

    #Check for horizontal, vertical, and diagonal wins for the given player (player)

    for r in range(Rows):
        for c in range(Cols-3):
            #Check for horizontal win (columns c, c+1, c+2, c+3 in row r)
            if board[r][c] == player and board[r][c+1] == player and board[r][c+2] == player and board[r][c+3] == player:
                return player
            elif board[r][c] == opponent and board[r][c+1] == opponent and board[r][c+2] == opponent and board[r][c+3] == opponent:
                return opponent

    for r in range(Rows-3):
        for c in range(Cols):
            #Check for vertical win (rows r, r+1, r+2, r+3 in column c)
            if board[r][c] == player and board[r+1][c] == player and board[r+2][c] == player and board[r+3][c] == player:
                return player
            elif board[r][c] == opponent and board[r+1][c] == opponent and board[r+2][c] == opponent and board[r+3][c] == opponent:
                return opponent

    for r in range(Rows-3):
        for c in range(Cols-3):
            #Check for diagonal win (rows r, r+1, r+2, r+3 in column c, c+1, c+2, c+3)
            if board[r][c] == player and board[r+1][c+1] == player and board[r+2][c+2] == player and board[r+3][c+3] == player:
                return player
            elif board[r][c] == opponent and board[r+1][c+1] == opponent and board[r+2][c+2] == opponent and board[r+3][c+3] == opponent:
                return opponent

    for r in range(3, Rows):
        for c in range(Cols-3):
            #Check for reverse diagonal win (rows r, r-1, r-2, r-3 in column c, c+1, c+2, c+3)
            if board[r][c] == player and board[r-1][c+1] == player and board[r-2][c+2] == player and board[r-3][c+3] == player:
                return player
            if board[r][c] == opponent and board[r-1][c+1] == opponent and board[r-2][c+2] == opponent and board[r-3][c+3] == opponent:
                return opponent

    #Count to keep track of top row pieces
    count = 0

    #Check if the top row is full (if all columns in the top row are not empty)
    for c in range(Cols):
        if board[0][c] != 2:
            count = count + 1
    #If the top row is full, return 3 to indicate a draw
    if count == Cols:
        return 3

    # return 2 if game is still ongoing
    return 2


#  Function to get the next player's turn (1 for player 2, 0 for player 1)
def get_turn(turn):
    
    #If the current turn is 0 (player 1), set the next turn to 1 (player 2)
    if turn == 0:
        turn = turn + 1
    
    else:
        #If the current turn is 1 (player 2), set the next turn to 0 (player 1)
        turn = turn + 1
        turn = turn % 2
    
    # return the next turn
    return turn


#  Function to check if a move is valid (if the column is not full)
def valid_move(board, col):
    
    # if the top row of the column is empty (2), then the move is valid
    if board[0][col] == 2:
        return True
    return False


#  Function to get a list of valid moves (columns that are not full)
def valid_moves(board):

    #list to keep track of valid moves
    moves = []
    
    #check each column in the top row of the board and add if empty (2)
    for c in range(Cols):
        if board[0][c] == 2:
            moves.append(c)
    return moves

#  Function to get the next open row in a given column
def get_next_open_row(board, col):
    #Loop through the rows from bottom to top (row 5 to row 0)
    for r in range(Rows-1, -1, -1):
        #Return the row number of the first empty spot (2) in the given column
        if board[r][col] == 2:
            return r

#  Function to print the board 
def print_board(board):
    print(board)
    
