"""
This is the Q-Learning file that contains the implementation of the Q-Learning algorithm for the Connect 4 game. 
This file is modeled from the original baseline code from: https://github.com/captnofdead/Connect4_Game.
It functions to perform the Q-Learning search, choose the best move, and evaluate the board state.

It includes a training function that trains the Q-Learning agent against an MCTS (100 simulations) agent, and saves the trained Q-table to a file.
It features shaped rewards (eval function) and epsilon decay for better training performance.

"""

# Necessary imports
import pickle
import random
import copy
import time
import gzip
import os

#From other files
import TreeNode
import Connect4MCTS
import Board
from Connect4Eval import evaluate


CC = 2 #Exploring desires

#Represents the cells on the board 
EMPTY = 2
AI_PLAYER = 0
OPPONENT = 1

#STATISTICS PER AGENT
Statistics_QL ={}

#Setter for the player and opponent turns
def set_player_opponent(player):
     global AI_PLAYER,OPPONENT
     AI_PLAYER = player
     OPPONENT = (player+1)%2

#function to load all the trained Q-tables from files
def load_tables():
    global qtable500, qtable1000, qtable2000
    qtable500 = load_existing_table("qtable500.dat.gz")
    qtable1000 = load_existing_table("qtable1000.dat.gz")
    qtable2000 = load_existing_table("qtable2000.dat.gz")

#helperfunction to load an existing Q-table from a file
def load_existing_table(filename):
    #to hold the loaded table
    table= {}

    #check if the file with the table exists
    if not os.path.exists(filename):
        return {}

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

#function to check if a move is legal (i.e. if the column is not full)
def islegal(board, col):
    if col < 0 or col >= len(board[0]):
        return False
    return board[0][col] == EMPTY

#function to get the next move from a human player (from baseline)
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


# ******** Q-LEARNING ALGORITHM **********

#Q-Learning
gamma = 0.7     # discount factor

epsilon = 1.0   # exploration rate (starts high, decays over training)
epsilon_start = 1.0
epsilon_end = 0.05
epsilon_decay = 0.998

alpha = 0.8     # learning rate
qtable500 = {}     # global Q table
qtable1000 = {}     # global Q table
qtable2000 = {}     # global Q table

# Shaped reward scaling (intermediate rewards smaller than terminal rewards)
SHAPE_SCALE = 0.1

#amount of training
TRAINING = 0

#Use the shared evaluation function as intermediate shaped reward
def get_shaped_reward(board, player):
    #scale the shaped reward to be smaller than terminal rewards
    return evaluate(board, player) * SHAPE_SCALE

# train all the tables and add to a file
def train():
    global qtable500,qtable1000,qtable2000
    qtable500 = trainer(500,"qtable500.dat.gz")
    qtable1000 = trainer(1000,"qtable1000.dat.gz")
    qtable2000 = trainer(2000,"qtable2000.dat.gz")

#function to get the appropriate Q-table based on the amount of training
def get_table(training):
    match training:
        case 500:
            return qtable500
        case 1000:
            return qtable1000
        case 2000:
            return qtable2000
        case _:
            raise ValueError(f"Unknown training: {training}")

#function to get the next move from the Q-learning agent based on the current board state and turn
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
    load_tables()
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

    #If we are exploring, choose a random move, else choose the best move based on the Q-table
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
        #get the shaped reward for the current state
        reward = get_shaped_reward(parent_node.state, AI_PLAYER)
        next_child = TreeNode.GetNeighbourMoves(parent_node.state, parent_node.turn)

        #if there are no next children, set max_next to 0.0, else get the max q-value of the next children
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

    #Update the Q-table for the last state-action pair
    if last_state_action is not None:
        if last_state_action not in qtable:
            qtable[last_state_action] = 0.0
        # Q-Learning update
        qtable[last_state_action] += alpha * (reward + gamma * max_next - qtable[last_state_action])
    return reward

#Train the q-table against MCTS 100, then save to the file
def trainer(training,filename):

    #start with a fresh table
    qtable = {}

    n = training #the times of trainning
    draw = qlearn = mcts = 0
    reward_episode = [0] * n


    #start the training sessions
    for i in range(n):

        print(i)

        # decay exploration rate over training
        global epsilon
        epsilon = max(epsilon_end, epsilon * epsilon_decay)

        #Set player and opponent
        set_player_opponent(i%2)

        #Keep track of the turns
        turn = 0

        #set up the board
        board = Board.create_board()

        #set up current node
        curr_node = TreeNode.TreeNode(board, None, 0)
        
        # Keep track of the last Q-learning action
        last_action = None

        while True:

            # Q-LEARNING TURN
            if turn == AI_PLAYER:

                curr_node, last_action = q_play(curr_node, qtable, True)

                if curr_node is None:
                    draw += 1
                    break

                 #check current state of the board after QL has played
                win_draw = Board.check_win_draw(curr_node.state)

                # If the game has ended, update the Q-table and break the loop
                if win_draw != 2:
                    reward_episode[i] += q_update(
                        curr_node, last_action, qtable
                    )

                    # Update the win/draw/loss counters based on the result
                    if win_draw == AI_PLAYER:
                        qlearn += 1
                    elif win_draw == OPPONENT:
                        mcts += 1
                    else:
                        draw += 1

                    break

            # MCTS TURN
            else:

                curr_node = Connect4MCTS.ql_training_mcts(
                    curr_node.state, turn, 100
                )

                # Update AFTER MCTS has responded
                reward_episode[i] += q_update(
                    curr_node, last_action, qtable
                )

                #check current state of the board after MCTS has played
                win_draw = Board.check_win_draw(curr_node.state)

                # Update the win/draw/loss counters based on the result
                if win_draw != 2:

                    if win_draw == AI_PLAYER:
                        qlearn += 1
                    elif win_draw == OPPONENT:
                        mcts += 1
                    else:
                        draw += 1

                    break

            # Switch players
            turn = turn ^ 1

    # Save freshly trained Q table
    with gzip.open(filename, "wb") as f:
        pickle.dump(qtable, f, protocol=pickle.HIGHEST_PROTOCOL)

    return qtable


# ******** MAIN **********

#train the q-learning agent against MCTS and save the trained Q-table to a file
def main():
    train()

#main to execute training
if __name__ == '__main__':
    main()

