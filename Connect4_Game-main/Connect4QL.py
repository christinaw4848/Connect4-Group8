#!/usr/bin/env python
# coding: utf-8

# Necessary imports
import pickle
import random
import copy
import time
import gzip
import os
import matplotlib.pyplot as plt

#From other files
import TreeNode
import Connect4MCTS
import Board


CC = 2 #Exploring desires

EMPTY = 2
AI_PLAYER = 0
OPPONENT = 1

#STATISTICS PER AGENT
Statistics_QL ={}

def set_player_opponent(player):
     global AI_PLAYER,OPPONENT
     AI_PLAYER = player
     OPPONENT = (player+1)%2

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


def islegal(board, col):
    if col < 0 or col >= len(board[0]):
        return False
    return board[0][col] == EMPTY

#Not used!!
def human_player(current_node, board, turn):
    print(f"Please select your next move 1 to {len(board[0])}")
    col = int(input()) - 1
    while not islegal(board, col):
        print("that column is filled or invalid, please enter another")
        col = int(input()) - 1
    board_cpy = copy.deepcopy(board)
    i = Board.get_next_open_row(board_cpy, col)
    board_cpy[i][col] = turn ^ 1
    return TreeNode.TreeNode(board_cpy, current_node, turn ^ 1)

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

#function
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

#function for reults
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
    root_node = TreeNode.TreeNode(copy.deepcopy(board),None,turn)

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

#Make moves (explore = true, then train, else, real games)
def q_play(parent_node,qtable,explore):
    next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.turn)
    if not next_child:
        return None, None
    
    #Only explore randomly during training!
    if (explore):
        exploit = random.uniform(0, 1) >= epsilon 
    else:
        exploit = True

    if not exploit:
        state = random.choice(next_child)
        key = str(parent_node.turn) + str(parent_node.state) + str(state)
        if (key not in qtable) and explore:
            qtable[key] = 0.0
        return TreeNode.TreeNode(state, parent_node, parent_node.turn ^ 1), key
    else:
        best_key = None
        best_state = None
        best_q = -float('inf')
        for state in next_child:
            key = str(parent_node.turn) + str(parent_node.state) + str(state)

            #define the q-value
            q_value = 0.0

            #If the key is not in the q table...
            if key not in qtable:
                #If we're exploring, update the q-table
                if explore:
                    qtable[key] = 0.0
            #If the key was found in the q-table, get q-value
            else:
                q_value = qtable[key]

            #check q-value
            if q_value > best_q:
                best_q = q_value
                best_key = key
                best_state = state

        return TreeNode.TreeNode(best_state, parent_node, parent_node.turn ^ 1), best_key

#Update the q values in training
def q_update(parent_node, last_state_action, qtable):

    #Check who won!
    win_val = Board.check_win_draw(parent_node.state)

    #if q-learning player wins, +reward
    if win_val == AI_PLAYER:
        reward = 100.0
        max_next = 0.0
    #if q-learning player loses, -reward
    elif win_val == OPPONENT:
        reward = -100.0
        max_next = 0.0
    #if a tie, - little reward
    elif win_val == 3:
        reward = -5.0
        max_next = 0.0

    #if game is ongoing...
    else:
        reward = 0.0
        next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.turn)
        if not next_child:
            max_next = 0.0
        else:
            score_max = -float('inf')
            for state in next_child:
                key = str(parent_node.turn) + str(parent_node.state) + str(state)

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


#Keep track of previous updates (by: AI)
#Needed AI to write this. Wasn't sure why Q-learning was losing, its
# cause it wasn't keeping track of previous moves
def update_episode(history, reward, qtable):

    #for each key in the history
    for key in reversed(history):

        #get the old q-value from the curr q-table
        old_q = qtable.get(key, 0.0)

        #update so that the history of rewards are kept track of
        qtable[key] += alpha * (reward - old_q)

        #take decay into account...
        reward *= gamma

#Train the q table, then save to the file
def trainer(training,filename):

    #start with a fresh table
    qtable = {}

    #keep track of previous moves!
    episode_history = []


    n = training #the times of trainning
    draw = qlearn = mcts = 0
    reward_episode = [0] * n


    #start the training sessions
    for i in range(n):

        print(i)

        #Set player and opponent
        set_player_opponent(i%2)

        #Keep track of the turns + rewards
        turn = 0
        reward = 0

        #set up the board
        board = Board.create_board()

        #set up current node
        curr_node = TreeNode.TreeNode(board, None, 0)

        #play QL vs MCTS (alternating first players)
        while True:

            #QL player
            if (turn == AI_PLAYER):
                # Q turn
                curr_node, last_action = q_play(curr_node,qtable,True)

                # a draw!
                if curr_node is None:
                    draw += 1
                    reward = -5.0

                    #update the reward history + current reward
                    reward_episode[i] += reward
                    update_episode(episode_history, reward, qtable)
                    break

                #keep track of the reward history!!
                episode_history.append(last_action)
                #reward_episode[i] += q_update(curr_node, last_action,qtable)

            #mcts player    
            if (turn == OPPONENT):

                # MCTS turn
                curr_node = Connect4MCTS.ql_training_mcts(curr_node.state, turn%2, 50)

            #Check winning
            win_draw = Board.check_win_draw(curr_node.state)

            #draw!
            if win_draw == 3:
                draw += 1
                reward = -5

            #curr AI won
            if win_draw == AI_PLAYER:
                qlearn += 1
                reward = 100

            #opponent won
            if win_draw == OPPONENT:
                mcts += 1
                reward = -100
            #reward_episode[i] += q_update(curr_node, last_action,qtable)
            #update_episode(episode_history, reward, qtable)

            #update current + previous
            reward_episode[i] += reward
            update_episode(episode_history, reward, qtable)
            break
            
        #next turn
            turn = turn ^ 1

    # Save freshly trained Q table
    with gzip.open(filename, "wb") as f:
        pickle.dump(qtable, f, protocol=pickle.HIGHEST_PROTOCOL)

    return qtable


def main():
    print("Hi!")

if __name__ == '__main__':
    main()

