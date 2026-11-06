#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pickle
import numpy as np
import random
import math
import Board
import TreeNode
import copy
import time
import gzip
import matplotlib.pyplot as plt
import numpy as np
import random
import math
import copy
Rows = 6 #was 5
Cols = 7 #was 6

"""def get_turn(turn):
    if turn == 0:
        turn = turn + 1
    else:
        turn = turn + 1
        turn = turn % 2
    return turn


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

CC = 2

def printstate(board):
    row = []
    for r in board:
        print(r)
    print("---------------")


def islegal(board,col):
    return board[0][col] == 2


# This is a function to simulate the game for human player
#     here we take the input from the user and play it on the board
def human_player(current_node, board, turn, level):
    printstate(board)
    print("Please select your  next move 1 to 6")
    col = int(input())
    while not islegal(board, col):
        print("that column is filled please enter another")
        col = int(input())
    board_cpy = copy.deepcopy(board)
    i = 0
    while board_cpy[i][col] == 2 and i < Rows - 1:
        i += 1
    print(i)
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
    # print(lists[0].state)
    if lists:
        child = lists[0]
    else:
        child = TreeNode.TreeNode(random.choice(TreeNode.GetNeighbourMoves(initial_node.state, initial_node.level)), initial_node,
                         initial_node.turn ^ 1, initial_node.level ^ 1)
    maxscore = -10
    for i in lists:
        if i.score > maxscore:
            child = i
            maxscore = i.score
    return child


def parta(node):
    initial_node = copy.deepcopy(node)
    turn = 0
    count = 0
    draw = 0
    winner2 = 0
    num_games = 1
    in_time = time.time()
    for _ in range(num_games):
        print(_)
        current_node = initial_node
        current_state = current_node.state
        lastmove = 0
        while Board.checkwin(current_state) == 2 and not Board.checkdraw(current_state):
            if turn == 0:
                current_node = mcts_n(current_node, 200)
                # current_node = human_player(current_node, current_state, turn, current_node.level)
                current_state = current_node.state
                print("MCTS_200 Move")
                printstate(current_state)
                lastmove = 1
            else:
                current_node = mcts_n(current_node, 6)
                current_state = current_node.state
                print("MCTS_40 Move")
                printstate(current_state)
                lastmove = 0
            turn = turn ^ 1
        if Board.checkdraw(current_state):
            draw += 1
        else:
            if lastmove == 0 and Board.checkwin(current_state) != 2:
                count += 1
            else:
                winner2 += 1
    print(time.time() - in_time)
    print("MCT40 = ", count, "Draw = ", draw, "MCT200 = ", winner2)


class QLNode():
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
    # next_node = parent_node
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
            next_node = TreeNode.TreeNode(last_state, parent_node, parent_node.turn ^ 1, parent_node.level ^ 1)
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
        qtable[last_state_action] += alpha * (reward + gamma * score_max - qtable[last_state_action])
    else:
        qtable[last_state_action] = 0
    return reward


def trainer():
    qtable = pickle.load(gzip.open("qplay.dat.gz", "rb"))
    qtable = {}
    initial_time = time.time()
    n = 10000
    draw = 0
    qlearn = 0
    mcts = 0
    start_time = time.time()
    print("Start")
    reward_episode = [0] * n
    i = 0
    while n > 0:
        print(n)
        # print("_________________NEW EPISODE_______________")
        board = Board.create_board(Cols, Rows)
        # printstate(board)
        initial_node = TreeNode.TreeNode(board, None, 0, 0)
        curr_node = mcts_n(initial_node, 40)

        # print("STARTT")
        # print("MCTS")
        # printstate(curr_node.state)
        while True:
            if Board.checkdraw(curr_node.state):
                draw += 1
                break
            elif Board.checkwin(curr_node.state) == 1:
                mcts += 1
                break
            curr_node, last_state_action = q_play(curr_node)
            # print("Q Learning")
            # printstate(curr_node.state)
            if Board.checkdraw(curr_node.state):
                draw += 1
                break
            elif Board.checkwin(curr_node.state) == 0:
                qlearn += 1
                break
            elif Board.checkwin(curr_node.state) == 1:
                mcts += 1
                break
            curr_node = mcts_n(curr_node, 40)
            # print("MCTS")
            # printstate(curr_node.state)
            reward_episode[i] += q_update(curr_node, last_state_action)
            # print(reward_episode[i])
        # print(reward_episode[i])
        i += 1
        # printstate(curr_node.state)
        n -= 1
    # print(len(qtable))
    # print(qtable)
    pickle.dump(qtable, gzip.open("qplay.dat.gz", "wb"),
                protocol=pickle.HIGHEST_PROTOCOL)
    print("MCTs = ", mcts, " Qlearn = ", qlearn, " Draw ", draw)
    # print(-start_time+time.time())
    # print(reward_episode[0])
    plt.plot(range(len(reward_episode)), reward_episode)
    plt.show()


def main():
    turn = 0
    count = 0
    draw = 0
    winner2 = 0
    num_games = 100
    in_time = time.time()
    board = Board.create_board()
    current_node = TreeNode.TreeNode(board, None, 0, 0)
    current_state = current_node.state
    lastmove = 0
    print("Enter game mode as given below: ")
    print("1) MCTS_40 vs MCTS_200")
    print("2) MC_n vs Q-Learning")

    inp = int(input())
    if inp == 1:
        parta(current_node)
    elif inp == 2:
        print("Input the value of n")
        n = inp = int(input())
        current_node = q_play(current_node)
    else:
        print("INVALID INPUT")


if __name__ == '__main__':
    main()

