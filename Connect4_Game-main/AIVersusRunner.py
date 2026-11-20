#necessary imports

#import the agents
import Connect4AB
import Connect4MCTS

#import the board
import Board

#import time for timer
import time

#import json cause we gonna be writing stuff to files
import json


#STATISTICS FOR ALPHA-BETA VS ALPHA-BETA RUNS
AB_AB_Statistics = []

# *** TESTING TIME BABYYYYY ******

#Saves and write Alpha-beta VS Alpha-beta configs to json files
def save_AB_AB_statistics(filename="AB_vs_AB_results.json"):

    # Writes it to the json file~
    with open(filename, "w") as file:
        json.dump(AB_AB_Statistics, file, indent=4)

    #notify user
    print("Statistics saved to", filename)


#setter for statistics
def set_stats(agent_1,metric_1,agent_2,metric_2):

    #dictionary to keep track of all stats in every config (for Json later)
    stats = {

        "configuration": {
            "agent_1": agent_1,
            "agent_metric_1": metric_1,
            "agent_2": agent_2,
            "agent_metric_2": metric_2,
            "games_played": 6
        },

        "agent_1": {
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "win_rate": 0.0,
            "average_runtime": 0.0,
            "average_plies": 0.0,
            "total_runtime": 0.0,
            "total_plies": 0
        },

        "agent_2": {
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "win_rate": 0.0,
            "average_runtime": 0.0,
            "average_plies": 0.0,
            "total_runtime": 0.0,
            "total_plies": 0
        },

        "starting_position": {
            "agent_1_first_games": 0,
            "agent_1_second_games": 0,
            "first_player_wins": 0,
            "first_player_win_rate": 0.0
        }
    }

    return stats


#Run alpha_beta VS alpha_beta, alternate turns
def AB_vs_AB(alpha_beta_depth_1,alpha_beta_depth_2,first_player):

    # Statistics for this game (currently empty, except for config)
    curr_game_stats = set_stats("Alpha-Beta",alpha_beta_depth_1,"Alpha-Beta",alpha_beta_depth_2)

    # print out the config cause this gets confusing fast
    print("Alpha-Beta Depth ",alpha_beta_depth_1, " Vs Alpha-Beta Depth ",alpha_beta_depth_2)

    #make the board
    board = Board.create_board()

    #timer!!!
    start_time = time.time()
    turn = 0 # keep track of who's turn it is

    #while continuing and not draww....
    while (Connect4MCTS.checkwin(board) == 2 and not Connect4MCTS.checkdraw(board)):

        #If it is the first player's turn (0 means player 1 goes first, 1 means player 2 goes first)
        if turn == first_player:
            # Alpha-Beta returns a board (with given depth)
            board = Connect4AB.move_board_alpha_beta(board, turn, alpha_beta_depth_1)
        else:
           board = Connect4AB.move_board_alpha_beta(board, turn, alpha_beta_depth_2)

        # Switch turns
        turn = Board.get_turn(turn)
    

    # Game finished!
    print("GAME OVER!")


#Run MCTS VS alpha_beta, alternate turns (INCOMPLETEEEE)
def MCTS_vs_AB(mcts_simulations,alpha_beta_depth,turn):
    
    #make the board
    board = Board.create_board()

    #timer!!!
    start_time = time.time()


    #Does MCTS go first (0) or second (1)
    MCTS_player = turn
    #0 always goes first
    turn = 0

    #establish who is first and who is second
    if (MCTS_player == 0):
        #MCTS is player 1
        print("\n **** MCTS starts. MCTS is player 1. Alpha-beta is player 2. ***** \n")
    
    else:
        #MCTS is player 2
        print("\n **** Alpha_beta starts. Alpha-beta is player 1. MCTS is player 2. *****\n")

    # MCTS needs its own root node
    current_node = Connect4MCTS.TreeNode(board, None, turn, Board.get_turn(turn))

    #while continuing and not draww....
    while (Connect4MCTS.checkwin(board) == 2 and not Connect4MCTS.checkdraw(board)):


        # Who's turn is ittt~
        if turn == MCTS_player:

            # print out whos turn it is
            #print("__MCTS ", mcts_simulations,"____")

            # MCTS returns a board (with given depth)
            current_node = Connect4MCTS.mcts_n(current_node, mcts_simulations)

            # Get the resulting board!!!
            board = current_node.state

        else:

            # print out whos turn it is
            #print("__AB-Depth ", alpha_beta_depth,"____")

            # Alpha-Beta returns a board (with given depth)
            board = Connect4AB.move_board_alpha_beta(board, turn, alpha_beta_depth)

            # Reinitialize MCTS's root using the new board (cause it uses diff tree, we rlly need to standardize this bruh)
            current_node = Connect4MCTS.TreeNode(
                board, None, turn, turn ^ 1
            )

        # Switch turns
        turn = Board.get_turn(turn)

    # Game finished!
    print("GAME OVER!")


    #check who won!
    winner = Connect4MCTS.checkwin(board)

    #Is it a draw?
    if Connect4MCTS.checkdraw(board):
        print("DRAW!")
    else:
        if(winner == MCTS_player):
            print("\n **** MCTS wins! *****\n")
        else:
            print("\n **** Alpha_beta wins! *****\n")
            

    #time yayyayayaya
    print("Game duration:", time.time() - start_time)

# ******** MAIN **********

def main():


    # ***** AB  VS  AB ********* 
    for i in range(6):
        first_player = (i%2)
        #3 times each taking turn first (2,2),(2,2)
        AB_vs_AB(2,2,first_player)    
    print("______________________")
    #save_AB_AB_statistics()


    

if __name__ == '__main__':
    main()
