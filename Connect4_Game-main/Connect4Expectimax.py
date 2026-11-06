# def expectimax(node, visited=None):
#     """Return exact expected utility in a finite MAX/CHANCE/LEAF tree.

#     Probabilities are valid, supplied in child order, and sum to one.
#     Every child must be evaluated, including a zero-probability child;
#     this convention fixes the trace expected by the marking tests.
#     """
#     if node.kind == 'LEAF':
#         return record_leaf(node, visited)
#     if node.kind not in ('MAX', 'CHANCE'):
#         raise ValueError('expectimax accepts only MAX/CHANCE/LEAF trees')
#     # Preserve supplied order and record leaves through recursive calls.
#     if node.kind == 'MAX':
#         v = -inf
#         for child in node.children:
#             v = max(v, expectimax(child, visited))
#         return v
#     elif node.kind == 'CHANCE':
#         v = 0
#         # This will work because it's given that the probabilities match the number of children.
#         for child, p in zip(node.children, node.probabilities):
#             v += p * expectimax(child, visited)
#         return v

import pygame

import Board
import copy
import time
import sys
import math


from ucimlrepo import fetch_ucirepo 
  
# fetch dataset 
connect_4 = fetch_ucirepo(id=26) 
  
# data (as pandas dataframes) 
X = connect_4.data.features 
y = connect_4.data.targets 
  
# metadata 
print(connect_4.metadata) 
  
# variable information 
print(connect_4.variables) 




BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

class TreeNode:
    def __init__(self, state, parent, turn, level):
        self.state = state
        self.score = 0
        self.visits = 0
        self.parent = parent
        self.children = []
        self.turn = turn
        self.Poss_Child = GetNeighbourMoves(state, level)
        self.level = level


Rows = 6
Cols = 7

# This function check if the game is draw
# it returns False if anyone player has won
# and if the game can be continued and none won
# else it returns true
def checkdraw(board):
    count = 0
    if checkwin(board) == 0 or checkwin(board) == 1:
        return False
    else:
        for c in range(len(board[0])):
            if board[0][c] != 2:
                count = count + 1
        if count == Cols:
            return True
    return False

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

def GetNeighbourMoves(parent_node, level):
    child_nodes = []
    for i in range(Cols):
        board_cpy = copy.deepcopy(parent_node)
        if board_cpy[0][i] == 2:
            for j in range(Rows):
                if board_cpy[Rows-j-1][i] == 2:
                    board_cpy[Rows-j-1][i] = level ^ 1
                    child_nodes.append(board_cpy)
                    break
    return child_nodes


# expectimax implementation here
AI_PLAYER = 0
OPPONENT = 1 # human, other AI?
SEARCH_DEPTH = 4
def expectimax_player(board):
    root = TreeNode(board, None, OPPONENT, OPPONENT)
    if (checkwin(board) != 2 or checkdraw(board) or not root.Poss_Child):
        return root

    best_child = root.Poss_Child[0]
    best_value = -math.inf
    for child_board in root.Poss_Child:
        child = TreeNode(child_board, root, AI_PLAYER, AI_PLAYER)
        value = expectimax(child, child_board, SEARCH_DEPTH - 1)
        if (value > best_value):
            best_value = value
            best_child = child_board
    return TreeNode(best_child, root, AI_PLAYER, AI_PLAYER)


def expectimax(node, board, depth = SEARCH_DEPTH):
    winner = checkwin(board)
    if (winner == AI_PLAYER):
        return 100000
    if (winner == OPPONENT):
        return -100000
    if (depth == 0):
        return evaluation_function(board)
    else:
        node.turn = AI_PLAYER if node.turn == OPPONENT else OPPONENT
        if (node.turn == AI_PLAYER):
            best_value = -math.inf
            for child in node.Poss_Child:
                child_node = TreeNode(child, node, OPPONENT, OPPONENT)
                value = expectimax(child_node, child, depth - 1)
                best_value = max(best_value, value)
            return best_value
        else:
            total_value = 0
            for child in node.Poss_Child:
                child_node = TreeNode(child, node, AI_PLAYER, AI_PLAYER)
                value = expectimax(child_node, child, depth - 1)
                total_value += value
            return total_value / len(node.Poss_Child) if node.Poss_Child else 0
        

def plys(board):
    return sum(1 for row in board for cell in row if cell != 2)

def evaluation_function(board):
    winner = checkwin(board)
    if winner == AI_PLAYER:
        return 100000
    if winner == OPPONENT:
        return -100000

    if plys(board) == 8:
        # do evaluation with datasest
        pass

    #evaluation function otherwise
    # centre positions, small values

    #evaluate horizontal, vertical, diagonal lines for both players:
    # four in a row: largest value
    # three in a row WITH empty space to add another one
    # two in a row
    # one in a row

    score = 0;
    return 0


# This is a function to simulate the game for human player
#     here we take the input from the user and play it on the board
def human_player(current_node, board, turn, level, col):
    # printstate(board)
    board_cpy = copy.deepcopy(board)
    # printstate(board_cpy)
    i = 0
    while board_cpy[i][col] == 2 and i < Rows-1:
        i += 1
    if board_cpy[i][col] != 2:
        i -= 1
    board_cpy[i][col] = turn ^ 1
    board = board_cpy
    # printstate(board)
    return TreeNode(board, current_node, turn ^ 1, level ^ 1)

# must modify this for expectimax
def game_driver(screen, SQAIZE, width, RADIUS):
    turn = 0
    count = 0
    draw = 0
    winner2 = 0
    num_games = 1
    in_time = time.time()

    # qtable = pickle.load(gzip.open(os.path.dirname(os.path.realpath(__file__))+"/qplay.dat.gz", "rb"))
    board = Board.create_board()
    current_node = TreeNode(board, None, 0, 0)
    current_state = current_node.state
    lastmove = 0
    while checkwin(current_state) == 2 and not checkdraw(current_state):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))
                px = event.pos[0]
                if turn == 0:
                    pygame.draw.circle(screen, RED, (px, int(SQAIZE/2)), RADIUS)
                else:
                    pygame.draw.circle(screen, YELLOW, (px, int(SQAIZE/2)), RADIUS)
            pygame.display.update()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if turn == 0:
                    px = event.pos[0]
                    col = int(math.floor(px/SQAIZE))
                    current_node = human_player(current_node, current_state, turn, current_node.level, col)
                    current_state = current_node.state
                    lastmove = 1
                else:
                    px = event.pos[0]
                    col = int(math.floor(px / SQAIZE))
                    # current_node = mcts_n(current_node, 200)
                    current_node = expectimax_player(current_state)
                    current_state = current_node.state
                    # printstate(current_state)
                    lastmove = 0
                turn = turn ^ 1
                draw_board(current_state, screen, SQAIZE, RADIUS)
    pygame.time.wait(3000)

def draw_board(board, screen, SQAIZE, RADIUS):
    for c in range(Cols):
        for r in range(Rows):
            pygame.draw.rect(screen, BLUE, (c*SQAIZE, r*SQAIZE+SQAIZE, SQAIZE, SQAIZE))
            if board[r][c] == 2:
                pygame.draw.circle(screen, BLACK, (int(c*SQAIZE+SQAIZE/2), int(r*SQAIZE+SQAIZE+SQAIZE/2)), RADIUS)
            if board[r][c] == 1:
                pygame.draw.circle(screen, RED, (int(c*SQAIZE+SQAIZE/2), int(r*SQAIZE+SQAIZE+SQAIZE/2)), RADIUS)
            if board[r][c] == 0:
                pygame.draw.circle(screen, YELLOW, (int(c*SQAIZE+SQAIZE/2), int(r*SQAIZE+SQAIZE+SQAIZE/2)), RADIUS)
    pygame.display.update()


def main():
    pygame.init()
    SQAIZE = 100
    width = Cols * SQAIZE
    height = (Rows + 1) * SQAIZE
    size = (width, height)
    RADIUS = int(SQAIZE/2-3)
    screen = pygame.display.set_mode(size)
    pygame.display.update()
    game_driver(screen, SQAIZE, width, RADIUS)


if __name__ == '__main__':
    main()
