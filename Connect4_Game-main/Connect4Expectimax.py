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
  
# fetch dataset from https://archive.ics.uci.edu/dataset/26/connect+4
connect_4 = fetch_ucirepo(id=26) 
  
# data (as pandas dataframes) 
X = connect_4.data.features 
y = connect_4.data.targets 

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
                    board_cpy[Rows-j-1][i] = level
                    child_nodes.append(board_cpy)
                    break
    return child_nodes


# expectimax implementation
AI_PLAYER = 0
OPPONENT = 1 # human, other AI

MAX_PLAYER = AI_PLAYER
MIN_PLAYER = OPPONENT

SEARCH_DEPTH = 6 # default depth used for human vs ai
AI_PLAYER_DEPTH = 6 # only used for ai vs ai
OPPONENT_DEPTH = 6 # only used for ai vs ai
FIRST_PLAYER = OPPONENT

def expectimax_player(board, max_player=AI_PLAYER, depth=SEARCH_DEPTH):
    global MAX_PLAYER, MIN_PLAYER
    MAX_PLAYER = max_player
    MIN_PLAYER = max_player ^ 1

    root = TreeNode(board, None, max_player, max_player)
    if (checkwin(board) != 2 or checkdraw(board) or not root.Poss_Child):
        return root

    best_child = root.Poss_Child[0]
    best_value = -math.inf
    for child_board in root.Poss_Child:
        child = TreeNode(child_board, root, MIN_PLAYER, MIN_PLAYER)
        value = expectimax(child, child_board, depth - 1)
        if (value > best_value):
            best_value = value
            best_child = child_board
    return TreeNode(best_child, root, max_player, max_player)

# a fine addition to my collection
def move_board_expectimax (board,max_player,depth):

    set_player_opponent(max_player)
    set_max_depth(depth)

    #set the exp stats
    global Statistics_EXP 
    Statistics_EXP  = set_exp_stats()

    #Set a counter for move time
    start_time = time.perf_counter()

    #game ended, just return root
    root = TreeNode(board, None, max_player, max_player)
    if (checkwin(board) != 2 or checkdraw(board) or not root.Poss_Child):
        return root.state

    best_child = root.Poss_Child[0]
    best_value = -math.inf
    for child_board in root.Poss_Child:
        child = TreeNode(child_board, root, MIN_PLAYER, MIN_PLAYER)
        value = expectimax(child, child_board, depth - 1)
        if (value > best_value):
            best_value = value
            best_child = child_board

    #before returning move, keep track of searching runtime (how long it took to make the move)
    Statistics_EXP["search_runtime"] = (time.perf_counter() - start_time)
    
    return TreeNode(best_child, root, max_player, max_player).state

def set_player_opponent(player):
     global AI_PLAYER,OPPONENT
     AI_PLAYER = player
     OPPONENT = player ^ 1
     global MAX_PLAYER,MIN_PLAYER
     MAX_PLAYER = AI_PLAYER
     MIN_PLAYER = OPPONENT

def set_max_depth(depth):
     global SEARCH_DEPTH
     SEARCH_DEPTH = depth


def expectimax(node, board, depth = SEARCH_DEPTH):
    winner = checkwin(board)
    if winner == MAX_PLAYER:
        return 100000
    if winner == MIN_PLAYER:
        return -100000
    if checkdraw(board):
        return 0
    if (depth == 0):
        return evaluation_function(board, node.turn)

    if node.turn == MAX_PLAYER:
        best_value = -math.inf
        for child in node.Poss_Child:
            child_node = TreeNode(child, node, MIN_PLAYER, MIN_PLAYER)
            value = expectimax(child_node, child, depth - 1)
            best_value = max(best_value, value)
        return best_value

    total_value = 0
    for child in node.Poss_Child:
        child_node = TreeNode(child, node, MAX_PLAYER, MAX_PLAYER)
        value = expectimax(child_node, child, depth - 1)
        total_value += value
    return total_value / len(node.Poss_Child) if node.Poss_Child else 0
        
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
    winner = checkwin(board)
    if winner == MAX_PLAYER:
        return 100000
    if winner == MIN_PLAYER:
        return -100000

    if plys(board) == 8:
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

    return evaluation_board(board, turn)


def evaluation_board(board, turn):
    return (
        evaluate_horizontal(board, turn)
        + evaluate_vertical(board, turn)
        + evaluate_diagonal(board, turn)
        + evaluate_reverse_diagonal(board, turn)
    )


def evaluate_horizontal(board, turn):
    curr_score = 0
    for r in range(Rows):
        for c in range(Cols - 3):
            player_count = 0
            opponent_count = 0
            empty_positions = []

            for i in range(4):
                if board[r][c + i] == MAX_PLAYER:
                    player_count += 1
                elif board[r][c + i] == MIN_PLAYER:
                    opponent_count += 1
                else:
                    empty_positions.append((r, c + i))

            curr_score += get_utility_piece(player_count, opponent_count)
            curr_score += get_utility_availability(
                board, turn, empty_positions, player_count, opponent_count
            )
            curr_score += get_utility_blocking(
                board, turn, empty_positions, player_count, opponent_count
            )
    return curr_score


def evaluate_vertical(board, turn):
    curr_score = 0
    for r in range(Rows - 3):
        for c in range(Cols):
            player_count = 0
            opponent_count = 0
            empty_positions = []

            for i in range(4):
                if board[r + i][c] == MAX_PLAYER:
                    player_count += 1
                elif board[r + i][c] == MIN_PLAYER:
                    opponent_count += 1
                else:
                    empty_positions.append((r + i, c))

            curr_score += get_utility_piece(player_count, opponent_count)
            curr_score += get_utility_availability(
                board, turn, empty_positions, player_count, opponent_count
            )
            curr_score += get_utility_blocking(
                board, turn, empty_positions, player_count, opponent_count
            )
    return curr_score


def evaluate_diagonal(board, turn):
    curr_score = 0
    for r in range(Rows - 3):
        for c in range(Cols - 3):
            player_count = 0
            opponent_count = 0
            empty_positions = []

            for i in range(4):
                if board[r + i][c + i] == MAX_PLAYER:
                    player_count += 1
                elif board[r + i][c + i] == MIN_PLAYER:
                    opponent_count += 1
                else:
                    empty_positions.append((r + i, c + i))

            curr_score += get_utility_piece(player_count, opponent_count)
            curr_score += get_utility_availability(
                board, turn, empty_positions, player_count, opponent_count
            )
            curr_score += get_utility_blocking(
                board, turn, empty_positions, player_count, opponent_count
            )
    return curr_score


def evaluate_reverse_diagonal(board, turn):
    curr_score = 0
    for r in range(3, Rows):
        for c in range(Cols - 3):
            player_count = 0
            opponent_count = 0
            empty_positions = []

            for i in range(4):
                if board[r - i][c + i] == MAX_PLAYER:
                    player_count += 1
                elif board[r - i][c + i] == MIN_PLAYER:
                    opponent_count += 1
                else:
                    empty_positions.append((r - i, c + i))

            curr_score += get_utility_piece(player_count, opponent_count)
            curr_score += get_utility_availability(
                board, turn, empty_positions, player_count, opponent_count
            )
            curr_score += get_utility_blocking(
                board, turn, empty_positions, player_count, opponent_count
            )
    return curr_score


def get_utility_piece(player_count, opponent_count):
    if player_count == 4 and opponent_count == 0:
        return 100000
    if player_count == 3 and opponent_count == 0:
        return 50
    if player_count == 2 and opponent_count == 0:
        return 10
    if player_count == 1 and opponent_count == 0:
        return 2
    if player_count == 0 and opponent_count == 1:
        return -2
    if player_count == 0 and opponent_count == 2:
        return -10
    if player_count == 0 and opponent_count == 3:
        return -50
    if player_count == 0 and opponent_count == 4:
        return -100000
    return 0


def get_next_open_row(board, col):
    for row in range(Rows - 1, -1, -1):
        if board[row][col] == 2:
            return row
    return None


def get_utility_availability(board, turn, empty_positions, player_count, opponent_count):
    curr_score = 0
    availability_bonus = 0
    bonus_added = False

    if player_count > 0 and opponent_count == 0:
        availability_bonus = 30
    elif opponent_count > 0 and player_count == 0:
        #encourage blocking
        availability_bonus = 30

    for row, col in empty_positions:
        next_available_row = get_next_open_row(board, col)
        if next_available_row is None:
            continue

        moves_until_open = max(0, next_available_row - row)
        curr_turn = turn if moves_until_open % 2 == 0 else turn ^ 1
        if curr_turn == MAX_PLAYER and not bonus_added:
            bonus_added = True
            curr_score += availability_bonus / (moves_until_open + 1)
    return curr_score


def get_utility_blocking(board, turn, empty_positions, player_count, opponent_count):
    if opponent_count != 3 or player_count != 0:
        return 0

    curr_score = 0
    for row, col in empty_positions:
        next_available_row = get_next_open_row(board, col)
        if next_available_row is None:
            continue

        moves_until_open = max(0, next_available_row - row)
        curr_turn = turn if moves_until_open % 2 == 0 else (turn ^ 1)
        if curr_turn == MAX_PLAYER:
            curr_score += 100
        else:
            curr_score -= 100
    return curr_score

# End of evaluation function components

# This is a function to simulate the game for human player
#     here we take the input from the user and play it on the board
def human_player(current_node, board, turn, level, col):
    if col < 0 or col >= Cols or board[0][col] != 2:
        return current_node

    board_cpy = copy.deepcopy(board)
    for row in range(Rows - 1, -1, -1):
        if board_cpy[row][col] == 2:
            board_cpy[row][col] = turn
            break

    next_turn = turn ^ 1
    return TreeNode(board_cpy, current_node, next_turn, next_turn)

# Checks which player to maximize for in ai vs. ai
def expectimax_player_for_turn(
    board,
    turn,
    ai_player_depth=AI_PLAYER_DEPTH,
    opponent_depth=OPPONENT_DEPTH,
):
    depth = ai_player_depth if turn == AI_PLAYER else opponent_depth
    return expectimax_player(board, max_player=turn, depth=depth)


# Allow either human or AI to have first move (this is only for human vs AI play which has been used to test the expectimax implementation and evaluation function)
def choose_first_player(screen, width, height):
    font = pygame.font.Font(None, 42)
    prompt = font.render("Press H for human first or A for AI first", True, YELLOW)
    prompt_rect = prompt.get_rect(center=(width // 2, height // 2))
    screen.fill(BLACK)
    screen.blit(prompt, prompt_rect)
    pygame.display.update()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_h:
                    return OPPONENT
                if event.key == pygame.K_a:
                    return AI_PLAYER


def game_driver(screen, SQAIZE, width, RADIUS, first_player=OPPONENT):
    global MAX_PLAYER, MIN_PLAYER, FIRST_PLAYER
    MAX_PLAYER = AI_PLAYER
    MIN_PLAYER = OPPONENT
    FIRST_PLAYER = first_player
    turn = first_player
    count = 0
    draw = 0
    winner2 = 0
    num_games = 1
    in_time = time.time()

    # qtable = pickle.load(gzip.open(os.path.dirname(os.path.realpath(__file__))+"/qplay.dat.gz", "rb"))
    board = Board.create_board()
    current_node = TreeNode(board, None, first_player, first_player)
    current_state = current_node.state
    lastmove = 0
    draw_board(current_state, screen, SQAIZE, RADIUS)
    while checkwin(current_state) == 2 and not checkdraw(current_state):
        if turn == AI_PLAYER:
            current_node = expectimax_player(current_state)
            current_state = current_node.state
            turn = turn ^ 1
            draw_board(current_state, screen, SQAIZE, RADIUS)
            continue

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))
                px = event.pos[0]
                if turn == OPPONENT:
                    pygame.draw.circle(screen, RED, (px, int(SQAIZE/2)), RADIUS)
                else:
                    pygame.draw.circle(screen, YELLOW, (px, int(SQAIZE/2)), RADIUS)
            pygame.display.update()
            if event.type == pygame.MOUSEBUTTONDOWN:
                px = event.pos[0]
                col = int(math.floor(px/SQAIZE))
                current_node = human_player(current_node, current_state, turn, current_node.level, col)
                if current_node.state == current_state:
                    continue
                current_state = current_node.state
                lastmove = 1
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


def expectimax_vs_expectimax_game(
    screen,
    SQAIZE,
    width,
    RADIUS,
    first_player,
    ai_player_depth=AI_PLAYER_DEPTH,
    opponent_depth=OPPONENT_DEPTH,
):
    global FIRST_PLAYER
    FIRST_PLAYER = first_player
    current_state = Board.create_board()
    turn = first_player
    draw_board(current_state, screen, SQAIZE, RADIUS)

    while checkwin(current_state) == 2 and not checkdraw(current_state):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()

        current_node = expectimax_player_for_turn(
            current_state,
            turn,
            ai_player_depth,
            opponent_depth,
        )
        current_state = current_node.state
        draw_board(current_state, screen, SQAIZE, RADIUS)
        turn = turn ^ 1
        pygame.time.wait(250)

    pygame.time.wait(3000)
    print("Game over. Winner: ", "AI" if checkwin(current_state) == AI_PLAYER else "Opponent" if checkwin(current_state) == OPPONENT else "Draw")
    

def expectimax_vs_expectimax(
    screen,
    SQAIZE,
    width,
    RADIUS,
    ai_player_depth=AI_PLAYER_DEPTH,
    opponent_depth=OPPONENT_DEPTH,
):
    global MAX_PLAYER, MIN_PLAYER
    for i in range(6):
        starter = AI_PLAYER if i % 2 == 0 else OPPONENT
        MAX_PLAYER = starter
        MIN_PLAYER = OPPONENT if starter == AI_PLAYER else AI_PLAYER
        expectimax_vs_expectimax_game(
            screen,
            SQAIZE,
            width,
            RADIUS,
            starter,
            ai_player_depth,
            opponent_depth,
        )

def main():
    global MAX_PLAYER, MIN_PLAYER
    # Set as True for expectimax AI vs expectimax AI, or False for human vs expectimax AI
    RUN_AI_SELF_PLAY = True
    pygame.init()
    SQAIZE = 100
    width = Cols * SQAIZE
    height = (Rows + 1) * SQAIZE
    size = (width, height)
    RADIUS = int(SQAIZE/2-3)
    screen = pygame.display.set_mode(size)
    pygame.display.update()
    if RUN_AI_SELF_PLAY:
        expectimax_vs_expectimax(
            screen,
            SQAIZE,
            width,
            RADIUS,
            ai_player_depth=2,
            opponent_depth=4,
        )
            
    # runs game for human to play AI
    else:
        MAX_PLAYER = AI_PLAYER
        MIN_PLAYER = OPPONENT
        first_player = choose_first_player(screen, width, height)
        game_driver(screen, SQAIZE, width, RADIUS, first_player)


if __name__ == '__main__':
    main()
