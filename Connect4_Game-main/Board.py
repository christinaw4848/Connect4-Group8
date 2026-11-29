
Rows = 6 #was 5
Cols = 7 #was 6

# changed params from 5, 6 to 6, 7
# fixed col and row issue
def create_board(n = Rows, m = Cols):
    Rows = n
    Cols = m
    return [[2 for c in range(Cols)] for r in range(Rows)]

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


def checkdraw(board):
    win = checkwin(board)
    if win == 0 or win == 1:
        return False
    else:
        for c in board[0]:
            if c == 2:
                return False
        return True

# This checks which player has won the game
# returns 0 if player 0 has won or 1 if player 1 has won
# returns 2 if none has won i.e. either draw or game can be continued
def checkwin(board):
    for r in range(Rows):
        for c in range(Cols - 3):
            if board[r][c] == 0 and board[r][c + 1] == 0 and board[r][c + 2] == 0 and board[r][c + 3] == 0:
                return 0
            if board[r][c] == 1 and board[r][c + 1] == 1 and board[r][c + 2] == 1 and board[r][c + 3] == 1:
                return 1

    for r in range(Rows - 3):
        for c in range(Cols):
            if board[r][c] == 0 and board[r + 1][c] == 0 and board[r + 2][c] == 0 and board[r + 3][c] == 0:
                return 0
            if board[r][c] == 1 and board[r + 1][c] == 1 and board[r + 2][c] == 1 and board[r + 3][c] == 1:
                return 1

    for r in range(Rows - 3):
        for c in range(Cols - 3):
            if board[r][c] == 0 and board[r + 1][c + 1] == 0 and board[r + 2][c + 2] == 0 and board[r + 3][c + 3] == 0:
                return 0
            if board[r][c] == 1 and board[r + 1][c + 1] == 1 and board[r + 2][c + 2] == 1 and board[r + 3][c + 3] == 1:
                return 1

    for r in range(3, Rows):
        for c in range(Cols - 3):
            if board[r][c] == 0 and board[r - 1][c + 1] == 0 and board[r - 2][c + 2] == 0 and board[r - 3][c + 3] == 0:
                return 0
            if board[r][c] == 1 and board[r - 1][c + 1] == 1 and board[r - 2][c + 2] == 1 and board[r - 3][c + 3] == 1:
                return 1
    return 2


"""def get_turn(turn):
    return 2 if turn == 1 else 1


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
    for r in range(Rows):
        if board[r][col] == 0:
            return r"""

#  Function to print the board 
def print_board(board):
    print(board)
    
