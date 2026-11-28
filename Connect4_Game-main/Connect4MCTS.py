# Necessary imports

import pickle
import os
import random
import math
import pygame as pygame
import copy
import time
import gzip


#From other files
import Board
import TreeNode


BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
CC = 2

#Will remove later
Rows = 6
Cols = 7 

AI_PLAYER = 0
OPPONENT = 1

#STATISTICS PER AGENT
Statistics_MCTS ={}

#setter for statistics
def set_stats():
    #dictionary to keep track of stats in every run (for Json later)
    stats = {
        "search_runtime": 0.0
    }

    return stats

#getter for statistics
def get_stats():
    return Statistics_MCTS


def set_player_opponent(player):
     global AI_PLAYER,OPPONENT
     AI_PLAYER = player
     OPPONENT = (player+1)%2


#NOT USED
# This is a function to simulate the game for human player
#     here we take the input from the user and play it on the board
def human_player(current_node, board, turn, col):

    board_cpy = copy.deepcopy(board)

    i = 0
    while board_cpy[i][col] == 2 and i < Rows-1:
        i += 1
    if board_cpy[i][col] != 2:
        i -= 1
    board_cpy[i][col] = turn
    board = board_cpy

    return TreeNode.TreeNode(board, current_node, turn^1)


# Function for selection in MCTS
# it selects the child which has the best uct score and returns it
# or selects the child which has not been visited even once
# Takes in a TreeNode
# Returns a TreeNode
def selection(parent_node):
    best_score = -10000
    best_child = parent_node
    for child in parent_node.children:
        if child.visits == 0:
            return child
        else:
            score = child.score / child.visits + math.sqrt(
                CC * math.log(parent_node.visits) / child.visits)
            if score > best_score:
                best_score = score
                best_child = child
    return best_child

# Creates a child TreeNode from Poss_Child and adds it to children
# Takes in a TreeNode
# Returns a TreeNode
def expansion(parent_node):
    next_node = parent_node.Poss_Child.pop(random.randint(0, len(parent_node.Poss_Child)-1))
    child = TreeNode.TreeNode(next_node, parent_node, 1 ^ parent_node.turn)
    parent_node.children.append(child)
    return child

# Propagate results of simulation to all parent nodes.
def update(result, parent_node):
    while parent_node is not None:

        #3 is a draw
        if result != 3:

            #Check which perspective (who should get the reward)
            if parent_node.parent is None:
                curr_player = parent_node.turn
            else:
                curr_player = parent_node.parent.turn

            #reward the player according to their perspective
            if result == curr_player:
                parent_node.score += 1
            else:
                parent_node.score -= 1

        parent_node.visits += 1
        parent_node = parent_node.parent

# simulate one random game
def simulation(board, turn):

    #make a new board + turns
    new_board = copy.deepcopy(board)
    curr_turn = turn

    #simulate one game!
    for i in range(Cols * Rows):

        #get moves
        moves = TreeNode.GetNeighbourMoves(new_board, curr_turn)

        #no more moves? Draw for 3!
        if not moves:
            return 3

        #choose random move to generate new board
        new_board = random.choice(moves)

        #check who won!
        win_draw_check = Board.check_win_draw(new_board)

        #return who won if someone has won
        if win_draw_check != 2:
            return win_draw_check

        curr_turn = curr_turn^1

    #It's a draw!
    return 3

#NOT USED
# simulate random games
def seven_simulation(board, turn):

    # track results
    results = [0, 0, 0]

    # "volley" of 7 games
    for i in range(7):
        new_board = copy.deepcopy(board)
        #need to reset turn
        curr_turn = turn

        for j in range(Cols*Rows):
            moves = TreeNode.GetNeighbourMoves(new_board, curr_turn)
            if not moves:
                break
            if j == 0 and i < len(moves):
                new_board = moves[i]
            else:
                new_board = random.choice(moves)
            if (Board.check_win_draw(new_board)!=2):
                break
            curr_turn = curr_turn ^ 1
        check = Board.check_win_draw(new_board)

        #it considers a draw as 2
        if(check == 3):
            check=2
        results[check] += 1

    # tied, return draw
    if results[0] == results[1]:
        return 2
    else:
        return results.index(max(results))


#MCTS 
def islegal(board,col):
    return board[0][col] == 2

def mcts_n(parent_node, n):

    #reference to the root node
    initial_node = parent_node

    # Do n iterations
    while n>0:
        n -= 1

        #start at the root node
        parent_node = initial_node

        #SELECTION PART (while there are nodes to explore and the game is ongoing...)
        while ((not parent_node.Poss_Child) and (parent_node.children) and (Board.check_win_draw(parent_node.state) == 2)):
            #keep looping through and selecting
            parent_node = selection(parent_node)

        #check if the game is done
        win_draw = Board.check_win_draw(parent_node.state)

        #if the game is ongoing and there are still nodes to explore... (EXPANSION PART)
        if win_draw == 2 and parent_node.Poss_Child:
            #expand those nodes
            parent_node = expansion(parent_node)

            #recheck if the game is done
            win_draw = Board.check_win_draw(parent_node.state)

        #if the game is ongoing... (SIMULATION PART)
        if win_draw == 2:
            win_draw = simulation(parent_node.state, parent_node.turn)

        #push it all back up! propogate values up (UPDATE PART)
        update(win_draw, parent_node)

    #Get the highest visits if no wins
    max_child = initial_node
    max_visits = -100

    #For all the children...
    for child_node in initial_node.children:

        if(child_node.visits > max_visits):
            max_child = child_node
            max_visits = child_node.visits

        #If there is a win in the children, then return it immediately!
        if Board.check_win_draw(child_node.state) == initial_node.turn:
            return child_node
       
    return max_child



def old_mcts_n(parent_node, n):

    # Copying is expensive
    initial_node = parent_node

    # Do n times
    while n > 0:
        if parent_node.Poss_Child:

            # If the parent has any possible children, expand into them
            parent_node = expansion(parent_node)

            # Play out a random game
            result = simulation(parent_node.state, parent_node.turn)
            update(result, parent_node)
            parent_node = initial_node
            n = n - 1

        else:

            # Pick a new node to expand into
            parent_node = selection(parent_node)

    lists = []
    parent_node = initial_node
    for i in parent_node.children:
        if Board.check_win_draw(i.state) == parent_node.turn:
            return i
        if not lists:
            lists.append(i)
        else:
            if lists[0].visits < i.visits:
                lists = [i]
            elif lists[0].visits == i.visits:
                lists.append(i)
    #print(lists[0].state)
    if lists:
        child = lists[0]
    else:
        child = TreeNode.TreeNode(random.choice(TreeNode.GetNeighbourMoves(initial_node.state, initial_node.turn)), initial_node, initial_node.turn ^ 1)
    
    maxscore = -10
    for i in lists:
        if i.score > maxscore:
            child = i
            maxscore = i.score
    return child

#RUN MCTS (FOR RESULTS)
def move_board_mcts(board, turn, n):

    #set stats
    global Statistics_MCTS
    Statistics_MCTS = set_stats()

    #Set a counter for move time
    start_time = time.perf_counter()

    #Do the thingy
    node = TreeNode.TreeNode(board, None, turn)
    board = mcts_n(node, n).state

    #before returning move, keep track of searching runtime (how long it took to make the move)
    Statistics_MCTS["search_runtime"] = (time.perf_counter() - start_time)

    return board

#RUN MCTS (FOR Q-LEARNING TRAINING)
def ql_training_mcts(board, turn, n):

    #set stats
    global Statistics_MCTS
    Statistics_MCTS = set_stats()

    #Do the thingy
    node = TreeNode.TreeNode(board, None, turn)

    return mcts_n(node, n)

#Drawing the board and stuff (NOT USED RIGHT NOW)
def game_driver(screen, SQAIZE, width, RADIUS):
    turn = 0
    count = 0
    draw = 0
    winner2 = 0
    num_games = 1
    in_time = time.time()

    # Load the Q-table from the same folder as this script
    qtable_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qplay.dat.gz")
    qtable = pickle.load(gzip.open(qtable_path, "rb"))
    board = Board.create_board()
    current_node = TreeNode.TreeNode(board, None, 0)
    current_state = current_node.state
    lastmove = 0
    px = 0
    game_running = True
    while game_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_running = False
            if event.type == pygame.MOUSEMOTION:
                px = event.pos[0]
            if event.type == pygame.MOUSEBUTTONDOWN:
                if Board.check_win_draw(current_state) != 2:
                    game_running = False
                else:
                    if turn == 0:
                        px = event.pos[0]
                        col = int(math.floor(px/SQAIZE))
                        if islegal(current_state, col):
                            current_node = human_player(current_node, current_state, turn, col)
                            current_state = current_node.state
                            lastmove = 1
                            turn = turn ^ 1
                    else:
                        px = event.pos[0]
                        col = int(math.floor(px / SQAIZE))
                        if islegal(current_state, col):
                            current_node = mcts_n(current_node, 200)
                            current_state = current_node.state
                            lastmove = 0
                            turn = turn ^ 1

        screen.fill(BLACK)        
        if turn == 0:
            pygame.draw.circle(screen, RED, (px, int(SQAIZE/2)), RADIUS)
        else:
            pygame.draw.circle(screen, YELLOW, (px, int(SQAIZE/2)), RADIUS)
        draw_board(current_state, screen, SQAIZE, RADIUS)
        pygame.display.update()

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

def main():
    pygame.init()
    SQAIZE = 100
    width = Cols * SQAIZE
    height = (Rows + 1) * SQAIZE
    size = (width, height)
    RADIUS = int(SQAIZE/2-3)
    screen = pygame.display.set_mode(size)
    game_driver(screen, SQAIZE, width, RADIUS)
    pygame.quit()

if __name__ == '__main__':
    main()
