#!/usr/bin/env python
# coding: utf-8

import pickle
import random
import math
import copy
import time
import gzip
import os
import matplotlib.pyplot as plt

import TreeNode

Rows = 6 #Rows
Cols = 7 #Cols
CC = 2 #Exploring desires

EMPTY = 2
P0 = 0
P1 = 1

#STATISTICS PER AGENT
Statistics_QL ={}

def set_player_opponent(player):
     global P0,P1
     P0 = player
     P1 = (player+1)%2

#Need to load all the tables!
def load_tables():
    global qtable50, qtable100, qtable200
    qtable50 = load_existing_table("qtable50.dat.gz")
    qtable100 = load_existing_table("qtable100.dat.gz")
    qtable200 = load_existing_table("qtable200.dat.gz")

def load_existing_table(filename):
    #to hold the loaded table
    table= {}

    #check if the file with the table exists
    if not os.path.exists(filename):
        raise FileNotFoundError(
            f"Missing trained Q-table: {filename}"
        )

    #open the table
    with gzip.open(filename, "rb") as f:
        table = pickle.load(f)

    #return the loaded table
    return table


#setter for statistics
def set_stats():
    #dictionary to keep track of stats in every run (for Json later)
    stats = {
        "search_runtime": 0.0
    }

    return stats

#getter for statistics
def get_stats():
    return Statistics_QL


def create_board(n=None, m=None):
    n = Rows if n is None else n
    m = Cols if m is None else m
    return [[EMPTY for _ in range(m)] for _ in range(n)]


def printstate(board):
    for r in board:
        print(r)
    print("-" * 15)


def print_board(board):
    print(board)


def islegal(board, col):
    if col < 0 or col >= len(board[0]):
        return False
    return board[0][col] == EMPTY


def get_turn(turn):
    return turn ^ 1


def valid_move(board, col):
    return islegal(board, col)


def valid_moves(board):
    return [c for c in range(len(board[0])) if board[0][c] == EMPTY]


def get_next_open_row(board, col):
    rows = len(board)
    for r in range(rows - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None


def checkwin(board):
    rows = len(board)
    cols = len(board[0])
    for r in range(rows):
        for c in range(cols - 3):
            if board[r][c] == P0 and board[r][c+1] == P0 and board[r][c+2] == P0 and board[r][c+3] == P0:
                return P0
            if board[r][c] == P1 and board[r][c+1] == P1 and board[r][c+2] == P1 and board[r][c+3] == P1:
                return P1
    for r in range(rows - 3):
        for c in range(cols):
            if board[r][c] == P0 and board[r+1][c] == P0 and board[r+2][c] == P0 and board[r+3][c] == P0:
                return P0
            if board[r][c] == P1 and board[r+1][c] == P1 and board[r+2][c] == P1 and board[r+3][c] == P1:
                return P1
    for r in range(rows - 3):
        for c in range(cols - 3):
            if board[r][c] == P0 and board[r+1][c+1] == P0 and board[r+2][c+2] == P0 and board[r+3][c+3] == P0:
                return P0
            if board[r][c] == P1 and board[r+1][c+1] == P1 and board[r+2][c+2] == P1 and board[r+3][c+3] == P1:
                return P1
    for r in range(3, rows):
        for c in range(cols - 3):
            if board[r][c] == P0 and board[r-1][c+1] == P0 and board[r-2][c+2] == P0 and board[r-3][c+3] == P0:
                return P0
            if board[r][c] == P1 and board[r-1][c+1] == P1 and board[r-2][c+2] == P1 and board[r-3][c+3] == P1:
                return P1
    return 2


def checkdraw(board):
    win = checkwin(board)
    if win == P0 or win == P1:
        return False
    for c in range(len(board[0])):
        if board[0][c] == EMPTY:
            return False
    return True


def final_move(board, move):
    if checkwin(board) == move:
        return True
    if checkdraw(board):
        return 3
    return False


# MCTS
def mcts_n(root_node, n):
    if checkwin(root_node.state) != 2 or checkdraw(root_node.state):
        return root_node

    for _ in range(n):
        node = root_node

        # Selection
        while not node.Poss_Child and node.children:
            node = TreeNode.selection(node)
            if checkwin(node.state) != 2 or checkdraw(node.state):
                break

        # Terminal
        if checkwin(node.state) != 2 or checkdraw(node.state):
            TreeNode.update(checkwin(node.state), node)
            continue

        # Expansion + Simulation + Backprop
        if node.Poss_Child:
            child = TreeNode.expansion(node)
            if child is None:
                TreeNode.update(checkwin(node.state), node)
                continue
            result = TreeNode.simulation(child.state, child.level)
            TreeNode.update(result, child)
        else:
            TreeNode.update(checkwin(node.state), node)

    # choose best child node
    if not root_node.children:
        moves = TreeNode.GetNeighbourMoves(root_node.state, root_node.level)
        if not moves:
            return root_node
        new_state = random.choice(moves)
        return TreeNode.TreeNode(new_state, root_node, root_node.turn ^ 1, root_node.level ^ 1)

    # choose the winnable child node
    for c in root_node.children:
        if checkwin(c.state) == (root_node.level ^ 1):
            return c

    # Otherwise, choose the one with the most visits
    max_visits = max(c.visits for c in root_node.children)
    candidates = [c for c in root_node.children if c.visits == max_visits]
    return max(candidates, key=lambda c: c.score / max(c.visits, 1))


def human_player(current_node, board, turn, level):
    printstate(board)
    print(f"Please select your next move 1 to {len(board[0])}")
    col = int(input()) - 1
    while not islegal(board, col):
        print("that column is filled or invalid, please enter another")
        col = int(input()) - 1
    board_cpy = copy.deepcopy(board)
    i = get_next_open_row(board_cpy, col)
    board_cpy[i][col] = turn ^ 1
    printstate(board_cpy)
    return TreeNode.TreeNode(board_cpy, current_node, turn ^ 1, level ^ 1)


def parta(node):
    in_time = time.time()
    count = 0
    draw = 0
    winner2 = 0
    num_games = 1
    for _ in range(num_games):
        turn = 0
        current_node = TreeNode.TreeNode(copy.deepcopy(node.state), None, 0, 0)
        current_state = current_node.state
        lastmove = 0
        while checkwin(current_state) == 2 and not checkdraw(current_state):
            if turn == 0:
                current_node = mcts_n(current_node, 200)
                print("MCTS_200 Move")
                lastmove = 1
            else:
                current_node = mcts_n(current_node, 6)
                print("MCTS_6 Move")
                lastmove = 0
            current_state = current_node.state
            printstate(current_state)
            turn ^= 1
        if checkdraw(current_state):
            draw += 1
        elif lastmove == 0 and checkwin(current_state) != 2:
            count += 1
        else:
            winner2 += 1
    print("elapsed:", time.time() - in_time)
    print("MCTS_6 wins =", count, "Draw =", draw, "MCTS_200 wins =", winner2)

#Q-Learning
gamma = 0.7     # discount factor
epsilon = 0.3   # exploration rate
alpha = 0.8     # learning rate
qtable50 = {}     # global Q table
qtable100 = {}     # global Q table
qtable200 = {}     # global Q table

#amount of training
TRAINING = 0

# train the tables and add to a file
def train():
    global qtable50,qtable100,qtable200
    qtable50 = trainer(50,"qtable50.dat.gz")
    qtable100 = trainer(100,"qtable100.dat.gz")
    qtable200 = trainer(200,"qtable200.dat.gz")

def get_table(training):
    match training:
        case 50:
            return qtable50
        case 100:
            return qtable100
        case 200:
            return qtable200
        case _:
            raise ValueError(f"Dunno training: {training}")

def move_board_ql(board, turn, training):

    #get global variables
    global Statistics_QL, qtable

    #Set the player and opponent turns
    set_player_opponent(turn)

    #get stats
    Statistics_QL = set_stats()

    #get timer for stats
    start_time = time.perf_counter()

    #create root node
    root_node = TreeNode.TreeNode(copy.deepcopy(board),None,turn,turn)

    #get the trained q-table
    qtable = get_table(training)

    #choose a move with the trained Q-table
    child_node,key = q_play(root_node,qtable,False)

    #check for valid moves
    if child_node is None:
        #no valid moves
        Statistics_QL["search_runtime"] = time.perf_counter() - start_time
        return board

    #get the statistics
    Statistics_QL["search_runtime"] = time.perf_counter() - start_time

    #return the board with the new move
    return child_node.state

def q_play(parent_node,qtable,explore):
    next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.level)
    if not next_child:
        return None, None
    
    #Only explore randomly during training!
    if (explore):
        exploit = random.uniform(0, 1) >= epsilon 
    else:
        exploit = True

    if not exploit:
        state = random.choice(next_child)
        key = str(parent_node.level) + str(parent_node.state) + str(state)
        if (key not in qtable) and explore:
            qtable[key] = 0.0
        return TreeNode.TreeNode(state, parent_node, parent_node.turn ^ 1, parent_node.level ^ 1), key
    else:
        best_key = None
        best_state = None
        best_q = -float('inf')
        for state in next_child:
            key = str(parent_node.level) + str(parent_node.state) + str(state)
            if (key not in qtable) and explore:
                qtable[key] = 0.0
            if qtable[key] > best_q:
                best_q = qtable[key]
                best_key = key
                best_state = state
        return TreeNode.TreeNode(best_state, parent_node, parent_node.turn ^ 1, parent_node.level ^ 1), best_key

def q_update(parent_node, last_state_action, qtable):
    win_val = checkwin(parent_node.state)
    draw_val = checkdraw(parent_node.state)

    if win_val == P0:
        reward = 100.0
        max_next = 0.0
    elif win_val == P1:
        reward = -100.0
        max_next = 0.0
    elif draw_val:
        reward = -5.0
        max_next = 0.0
    else:
        reward = 0.0
        next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.level)
        if not next_child:
            max_next = 0.0
        else:
            score_max = -float('inf')
            for state in next_child:
                key = str(parent_node.level) + str(parent_node.state) + str(state)
                if key not in qtable:
                    qtable[key] = 0.0
                if qtable[key] > score_max:
                    score_max = qtable[key]
            max_next = score_max

    if last_state_action is not None:
        if last_state_action not in qtable:
            qtable[last_state_action] = 0.0
        # Q-Learning update
        qtable[last_state_action] += alpha * (reward + gamma * max_next - qtable[last_state_action])
    return reward

#Train the q table, then save to the file
def trainer(training,filename):

    #start with a fresh table
    qtable = {}

    n = training #the times of trainning
    draw = qlearn = mcts = 0
    reward_episode = [0] * n

    for i in range(n):
        print(n - i)
        board = create_board(Rows, Cols)
        curr_node = mcts_n(TreeNode.TreeNode(board, None, 0, 0), 40)

        while True:
            # Q turn
            curr_node, last_action = q_play(curr_node,qtable,True)
            if curr_node is None:
                draw += 1
                break
            reward_episode[i] += q_update(curr_node, last_action,qtable)

            if checkdraw(curr_node.state):
                draw += 1
                break
            if checkwin(curr_node.state) == P0:
                qlearn += 1
                break

            # MCTS turn
            curr_node = mcts_n(curr_node, 10)

            if checkdraw(curr_node.state):
                draw += 1
                break
            if checkwin(curr_node.state) == P1:
                mcts += 1
                reward_episode[i] += q_update(curr_node, last_action,qtable)
                break

    # Save freshly trained Q table
    with gzip.open(filename, "wb") as f:
        pickle.dump(qtable, f, protocol=pickle.HIGHEST_PROTOCOL)

    return qtable


def main():
    board = create_board(Rows, Cols)
    current_node = TreeNode.TreeNode(board, None, 0, 0)

    print("Enter game mode as given below: ")
    print("1) MCTS_6 vs MCTS_200")
    print("2) MCTS vs Q-Learning")

    inp = int(input())
    if inp == 1:
        parta(current_node)
    elif inp == 2:
        trainer()
    else:
        print("INVALID INPUT")


if __name__ == '__main__':
    main()

