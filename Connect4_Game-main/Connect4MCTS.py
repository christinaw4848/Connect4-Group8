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
    initial_node = copy.deepcopy(parent_node)
    while n > 0 and Board.checkwin(parent_node.state) == 2 and not Board.checkdraw(parent_node.state):
        if parent_node.Poss_Child and random.uniform(0, 1) >= 0:
            parent_node = TreeNode.expansion(parent_node)
            result = TreeNode.simulation(parent_node.state, parent_node.level)
            TreeNode.update(result, parent_node)
            parent_node = initial_node
            n = n - 1
        else:
            parent_node = TreeNode.selection(parent_node)

    parent_node = initial_node
    lists = []
    parent_node = initial_node
    for i in parent_node.children:
        if Board.checkwin(i.state) == parent_node.turn:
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
        while Board.checkwin(current_state) == 2 and not Board.checkdraw(current_state):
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
        if Board.checkdraw(current_state):
            draw += 1
        else:
            if lastmove == 0 and Board.checkwin(current_state) != 2:
                count += 1
            else:
                winner2 += 1
    print(time.time()-in_time)
    print("MCT40 = ", count, "Draw = ", draw, "MCT200 = ", winner2)



class qlnode():
    def __init__(self, qtable, alpha, gamma, epsilon):
        self.epsilon = epsilon
        self.q_table = qtable
        self.tot_reward = 0
        self.alpha = alpha
        self.gamma = gamma


gamma = 0.7
epsilon = 0.3
alpha = 0.8


def q_play(parent_node):
    next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.level)
    exploit_or_not = random.uniform(0, 1)
    last_state = parent_node.state
    last_state_action = str(last_state)
    #next_node = parent_node
    if not next_child:
        return None, None
    else:
        # print(epsilon)
        if exploit_or_not < epsilon:
            i = random.choice(next_child)
            key = str(parent_node.state) + str(i)
            if key not in qtable:
                qtable[key] = 0
            next_node = TreeNode.TreeNode(i, parent_node, parent_node.turn ^ 1, parent_node.level ^ 1)
        else:
            score_max = -10000000
            for i in next_child:
                key = str(parent_node.state) + str(i)
                if key not in qtable:
                    qtable[key] = 0
                if key in qtable and qtable[key] > score_max:
                    score_max = qtable[key]
                    last_state_action = key
                    last_state = i
            next_node = TreeNode.__dict__TreeNode(last_state, parent_node, parent_node.turn ^ 1, parent_node.level ^ 1)
        return next_node, last_state_action


qtable = {}


def q_update(parent_node, last_state_action):
    score_max = -10000000
    best_state = parent_node.state
    next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.level)
    reward = 0
    flag = True
    for i in next_child:
        key = str(parent_node.state) + str(i)
        if key not in qtable:
            qtable[key] = 0
        if score_max < qtable[key]:
            best_state = i
            score_max = qtable[key]
        if Board.checkwin(i) == parent_node.level ^ 1:
            reward = 100
        elif Board.checkwin(i) == parent_node.level:
            reward = -100
    draw_val = Board.checkdraw(best_state)
    win_val = Board.checkwin(best_state)
    if flag:
        if not draw_val:
            reward = -1
        elif draw_val:
            reward = -5
        elif win_val == parent_node.level ^ 1:
            reward = 100
        elif win_val == parent_node.level:
            reward = -100
    if last_state_action in qtable:
        qtable[last_state_action] += alpha * (reward + gamma*score_max - qtable[last_state_action])
    else:
        qtable[last_state_action] = 0
    return reward


def game_driver(screen, SQAIZE, width, RADIUS):
    turn = 0
    count = 0
    draw = 0
    winner2 = 0
    num_games = 1
    in_time = time.time()

    # MUST CHANGE LINK HERE
    # Original link: C:\\Users\\agraw\\PycharmProjects\\AI-Assignment2\\20180827_final_5.dat.gz
    qtable = pickle.load(gzip.open(os.path.dirname(os.path.realpath(__file__))+"/qplay.dat.gz", "rb"))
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
                if Board.checkwin(current_state) != 2 or Board.checkdraw(current_state):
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
