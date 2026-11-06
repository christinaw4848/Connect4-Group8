
Rows = 6 #was 5
Cols = 7 #was 6

# changed params from 5, 6 to 6, 7
# fixed col and row issue
def create_board(n = Rows, m = Cols):
    Rows = n
    Cols = m
    return [[2 for c in range(Cols)] for r in range(Rows)]

def final_move(board, move):
    for r in range(Rows):
        for c in range(Cols-3):
            if board[r][c] == move and board[r][c+1] == move and board[r][c+2] == move and board[r][c+3] == move:
                return True

    for r in range(Rows-3):
        for c in range(Cols):
            if board[r][c] == move and board[r+1][c] == move and board[r+2][c] == move and board[r+3][c] == move:
                return True

    for r in range(Rows-3):
        for c in range(Cols-3):
            if board[r][c] == move and board[r+1][c+1] == move and board[r+2][c+2] == move and board[r+3][c+3] == move:
                return True

    for r in range(3, Rows):
        for c in range(Cols-3):
            if board[r][c] == move and board[r-1][c+1] == move and board[r-2][c+2] == move and board[r-3][c+3] == move:
                return True

    count = 0

    for c in range(Cols):
        if board[0][c] != 0:
            count = count + 1
    if count == Cols:
        return 3

    return False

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


def valid_move(board, turn):
    if board[0][turn] == 0:
        return True
    return False


def valid_moves(board):
    moves = []
    for c in range(Cols):
        if board[0][c] == 0:
            moves.append(c)
    return moves


def get_next_open_row(board, col):
    for r in range(Rows):
        if board[r][col] == 0:
            return r"""


def print_board(board):
    print(board)
    
