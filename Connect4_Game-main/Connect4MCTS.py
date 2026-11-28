import pickle
import sys
import os

# import numpy as np
import random
import math

import pygame as pygame

import Board
import TreeNode
import copy
import time
import gzip
# import matplotlib.pyplot as plt

BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

Rows = 6
Cols = 7 #changed from 5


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

def printstate(board):
    lol = board

def islegal(board,col):
    return board[0][col] == 2

# This is a function to simulate the game for human player
#     here we take the input from the user and play it on the board
def human_player(current_node, board, turn, level, col):
    printstate(board)
    board_cpy = copy.deepcopy(board)
    printstate(board_cpy)
    i = 0
    while board_cpy[i][col] == 2 and i < Rows-1:
        i += 1
    if board_cpy[i][col] != 2:
        i -= 1
    board_cpy[i][col] = turn ^ 1
    board = board_cpy
    printstate(board)
    return TreeNode.TreeNode(board, current_node, turn ^ 1, level ^ 1)

def mcts_n(parent_node, n):

    # Copy the parent node for later.
    initial_node = copy.deepcopy(parent_node)

    # Do n times
    while n > 0 and Board.check_win_draw(parent_node.state) == 2:
        if parent_node.Poss_Child:

            # If the parent has any possible children, expand into them
            parent_node = TreeNode.expansion(parent_node)

            # Play out a random game
            result = TreeNode.simulation(parent_node.state, parent_node.level)
            TreeNode.update(result, parent_node)
            parent_node = initial_node
            n = n - 1

        else:

            # Pick a new node to expand into
            parent_node = TreeNode.selection(parent_node)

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
        child = TreeNode.TreeNode(random.choice(TreeNode.GetNeighbourMoves(initial_node.state, initial_node.level)), initial_node, initial_node.turn ^ 1, initial_node.level ^ 1)
    
    maxscore = -10
    for i in lists:
        if i.score > maxscore:
            child = i
            maxscore = i.score
    return child

def move_board_mcts(board, turn, n):

    #set stats
    global Statistics_MCTS
    Statistics_MCTS = set_stats()

    #Set a counter for move time
    start_time = time.perf_counter()

    #Do the thingy
    node = TreeNode.TreeNode(board, None, turn, turn)
    board = mcts_n(node, n).state

    #before returning move, keep track of searching runtime (how long it took to make the move)
    Statistics_MCTS["search_runtime"] = (time.perf_counter() - start_time)

    return board




def MCTS_vs_MCTS():
    turn = 0
    count = 0
    draw = 0
    winner2 = 0
    num_games = 10
    in_time = time.time()
    for _ in range(num_games):
        print(_)
        board = Board.create_board()
        current_node = TreeNode.TreeNode(board, None, 0, 0)
        current_state = current_node.state
        lastmove = 0
        while Board.check_win_draw(current_state) == 2:
            if turn == 0:
                print("__MCTS-200__")
                current_node = mcts_n(current_node, 2000)
                # current_node = human_player(current_node, current_state, turn, current_node.level)
                current_state = current_node.state
                lastmove = 1
            else:
                print("__MCTS-40__")
                current_node = mcts_n(current_node, 6)
                current_state = current_node.state
                lastmove = 0
            turn = turn ^ 1
        print("GAME-CHANGE")
        if Board.check_win_draw(current_state) == 3:
            draw += 1
        else:
            if lastmove == 0 and Board.check_win_draw(current_state) != 2:
                count += 1
            else:
                winner2 += 1
    print(time.time()-in_time)
    print("MCT40 = ", count, "Draw = ", draw, "MCT200 = ", winner2)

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
    current_node = TreeNode.TreeNode(board, None, 0, 0)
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
                            current_node = human_player(current_node, current_state, turn, current_node.level, col)
                            current_state = current_node.state
                            lastmove = 1
                            turn = turn ^ 1
                    else:
                        px = event.pos[0]
                        col = int(math.floor(px / SQAIZE))
                        if islegal(current_state, col):
                            current_node = mcts_n(current_node, 200)
                            current_state = current_node.state
                            printstate(current_state)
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
