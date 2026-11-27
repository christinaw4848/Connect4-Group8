#necessary imports

#import the agents
import Connect4AB
import Connect4Minimax
import Connect4MCTS

#Run several at the same time
import multiprocessing


#import the board
import Board

#import time for timer
import time

#import json cause we gonna be writing stuff to files
import json

#STATISTICS FOR ALL RUNS
MASTER_STATS = []

# *** TESTING TIME BABYYYYY ******

#function to save and write configs to json files
def save_statistics(filename):

    #write it to the json file
    with open(filename, "w") as file:
        json.dump(MASTER_STATS, file, indent=4)

    #notify user
    #print("Statistics saved to", filename)
    MASTER_STATS.clear()

#setter for statistics
def set_stats(agent_1,metric_1,agent_2,metric_2,games_played=6):

    #dictionary to keep track of all stats in every config (for Json later)
    stats = {

        "configuration": {
            "agent_1": agent_1,
            "agent_metric_1": metric_1,
            "agent_2": agent_2,
            "agent_metric_2": metric_2,
            "games_played": games_played,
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
            "first_player_wins": 0,
            "first_player_win_rate": 0.0
        }
    }

    return stats

def update_runtime_ply(curr_stats, move_stats, agent):
    curr_stats[agent]["total_runtime"] += move_stats["search_runtime"]
    curr_stats[agent]["total_plies"] += 1

#Unfinished
def game_over_stats(winner,curr_stats,agent_1_player):

    # 3 means its a draw
    if winner == 3:
        #print("DRAW")

        #Update the stats boisss
        curr_stats["agent_1"]["draws"] += 1
        curr_stats["agent_2"]["draws"] += 1

    #it was not a draw
    else:

        # did the first agent win?
        if winner == agent_1_player:

            #update the stats
            curr_stats["agent_1"]["wins"] += 1
            curr_stats["agent_2"]["losses"] += 1
            #print("Agent 1 wins!")


        #did the second agent win
        else:
            #update the stats
            curr_stats["agent_2"]["wins"] += 1
            curr_stats["agent_1"]["losses"] += 1
            #print("Agent 2 wins!")

        # did the starting player win?
        if winner == 0:
            curr_stats["starting_position"]["first_player_wins"] += 1

    #calculate the averges
    curr_stats = calculate_config_averages(curr_stats,6)

#choose which algorithm + make the move
def algorithm_make_move(algorithm,agent,metric,curr_stats,turn,board):

    match algorithm:
        case "Alpha-Beta":
            # Agent_1 does a move using alpha_beta, and returns the new board
            board = Connect4AB.move_board_alpha_beta(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4AB.get_alpha_beta_stats().copy()
        case "Minimax":
            # Agent_2 does a move using alpha_beta, and returns the new board
            board = Connect4Minimax.move_board_minimax(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4Minimax.get_minimax_stats().copy()
            # update the current agent's statistics
        case "Expectimax":
            print("\nDEFAULT")
            # Agent_2 does a move using alpha_beta, and returns the new board
            board = Connect4Minimax.move_board_minimax(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4Minimax.get_minimax_stats().copy()

    # update the current agent's statistics
    update_runtime_ply(curr_stats,move_stats,agent)

    return board;

#Run alpha_beta VS alpha_beta, alternate turns
def AGENT_vs_AGENT(algorithm_1,metric_1,algorithm_2,metric_2):

    # statistics for the current config  (currently empty, except for config)
    curr_config_stats = set_stats(algorithm_1,metric_1,algorithm_2,metric_2,)

    # print out the config cause this gets confusing fast
    print("\n\n",algorithm_1,": ",metric_1," VS ",algorithm_2,": ",metric_2,)

    # play for six games
    for game in range(6):

        # agent_1 starts (is Player 1 = 0) in games 0, 2, 4
        # agent_2 starts (is Player 1 = 0) in games 1, 3, 5
        agent_1_player = game % 2

        #make the board
        board = Board.create_board()

        # keep track of who's turn it currently is
        turn = 0 

        #What game we at babyyyy
        #print("\nGame", game + 1)

        #while continuing and not draww....
        while (Board.final_move_better(board) == 2):

            #Agent_1 is firsttt
            if turn == agent_1_player:
                board = algorithm_make_move(algorithm_1,"agent_1",metric_1,curr_config_stats,turn,board)
            else:
                board = algorithm_make_move(algorithm_2,"agent_2",metric_2,curr_config_stats,turn,board)
            
            # Switch turns
            turn = Board.get_turn(turn)

        #Game is now over~ Check who won!
        winner = Board.final_move_better(board)
        game_over_stats(winner,curr_config_stats,agent_1_player)

    #Append!
    MASTER_STATS.append(curr_config_stats)

#calculate all the configuration averages
def calculate_config_averages(curr_stats,games_played):

    #for botha agents...
    for agent in ["agent_1", "agent_2"]:

        #get the current stats of the agent
        stats = curr_stats[agent]

        # calculate win rate (#wins/ #games played x 100)
        stats["win_rate"] = (stats["wins"] / games_played) * 100

        # calculate average runtime (total_runtime for the agent/ #games played)
        stats["average_runtime"] = stats["total_runtime"] / games_played

        # calculate average plies (total_plies for the agent/ #games played)
        stats["average_plies"] = stats["total_plies"] / games_played

    # calculate win rate for first move (#wins/ #games played x 100)
    curr_stats["starting_position"]["first_player_win_rate"] = (curr_stats["starting_position"]["first_player_wins"]/ games_played) * 100

    #return the updated stats with all the averages calculated
    return curr_stats

#DELETE SOON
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


#4 minutes to run (can split to more mains or transfer to more mains grrr)
#Alpha-beta metric: 2,4,6
#Minimax metric: 2,4,5


#Alba-beta vs ALL mains 

def main_ab_vs_ab():

    print("\nAB VS AB RUNNING")

    # ***** AB  VS  AB ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",4)
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",6)

    AGENT_vs_AGENT("Alpha-Beta",4,"Alpha-Beta",4)
    AGENT_vs_AGENT("Alpha-Beta",4,"Alpha-Beta",6)

    AGENT_vs_AGENT("Alpha-Beta",6,"Alpha-Beta",6)
    save_statistics("AB_vs_AB_results.json")

    print("\nAB VS AB SAVED")



    # ***** AB  VS  EXP ********* 

    # ***** AB  VS  MCTS ********* 

    # ***** AB  VS  QL ********* 

    # ***** MINIMAX  VS  EXP ********* 

    # ***** MINIMAX  VS  MCTS ********* 

    # ***** MINIMAX  VS  QL ********* 

    # ***** EXP  VS  EXP ********* 

    # ***** EXP  VS  MCTS ********* 

    # ***** EXP  VS  QL ********* 


    # ***** MCTS  VS  MCTS ********* 

    # ***** MCTS  VS  QL ********* 

    # ***** QL  VS  QL ********* 

def main_ab_vs_minmax():
    print("\nAB VS MINMAX RUNNING")
    
    # ***** AB  VS  MINIMAX ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Minimax",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Minimax",4)
    AGENT_vs_AGENT("Alpha-Beta",2,"Minimax",5)

    AGENT_vs_AGENT("Alpha-Beta",4,"Minimax",2)
    AGENT_vs_AGENT("Alpha-Beta",4,"Minimax",4)
    AGENT_vs_AGENT("Alpha-Beta",4,"Minimax",5)

    AGENT_vs_AGENT("Alpha-Beta",6,"Minimax",2)
    AGENT_vs_AGENT("Alpha-Beta",6,"Minimax",4)
    AGENT_vs_AGENT("Alpha-Beta",6,"Minimax",5)

    save_statistics("AB_vs_MINMAX_results.json")

    print("\nAB VS MINMAX SAVED")

def main_ab_vs_exp():
    print("\nAB VS EXP RUNNING")
    
    # ***** AB  VS  EXP ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Expectimax",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Expectimax",4)
    AGENT_vs_AGENT("Alpha-Beta",2,"Expectimax",5)

    AGENT_vs_AGENT("Alpha-Beta",4,"Expectimax",2)
    AGENT_vs_AGENT("Alpha-Beta",4,"Expectimax",4)
    AGENT_vs_AGENT("Alpha-Beta",4,"Expectimax",5)

    AGENT_vs_AGENT("Alpha-Beta",6,"Expectimax",2)
    AGENT_vs_AGENT("Alpha-Beta",6,"Expectimax",4)
    AGENT_vs_AGENT("Alpha-Beta",6,"Expectimax",5)

    save_statistics("AB_vs_EXP_results.json")

    print("\nAB VS EXP SAVED")

def main_ab_vs_mcts():
    print("\nAB VS MCTS RUNNING")
    
    # ***** AB  VS  MCTS ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"MCTS",100)
    AGENT_vs_AGENT("Alpha-Beta",2,"MCTS",1000)
    AGENT_vs_AGENT("Alpha-Beta",2,"MCTS",2000)

    AGENT_vs_AGENT("Alpha-Beta",4,"MCTS",100)
    AGENT_vs_AGENT("Alpha-Beta",4,"MCTS",1000)
    AGENT_vs_AGENT("Alpha-Beta",4,"MCTS",2000)

    AGENT_vs_AGENT("Alpha-Beta",6,"MCTS",100)
    AGENT_vs_AGENT("Alpha-Beta",6,"MCTS",1000)
    AGENT_vs_AGENT("Alpha-Beta",6,"MCTS",2000)

    save_statistics("AB_vs_MCTS_results.json")

    print("\nAB VS MCTS SAVED")

def main_ab_vs_ql():
    print("\nAB VS QL RUNNING")
    
    # ***** AB  VS  QL ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Q-Learning",100)
    AGENT_vs_AGENT("Alpha-Beta",2,"Q-Learning",1000)
    AGENT_vs_AGENT("Alpha-Beta",2,"Q-Learning",2000)

    AGENT_vs_AGENT("Alpha-Beta",4,"Q-Learning",100)
    AGENT_vs_AGENT("Alpha-Beta",4,"Q-Learning",1000)
    AGENT_vs_AGENT("Alpha-Beta",4,"Q-Learning",2000)

    AGENT_vs_AGENT("Alpha-Beta",6,"Q-Learning",100)
    AGENT_vs_AGENT("Alpha-Beta",6,"Q-Learning",1000)
    AGENT_vs_AGENT("Alpha-Beta",6,"Q-Learning",2000)

    save_statistics("AB_vs_QL_results.json")

    print("\nAB VS QL SAVED")

#Minimax vs All mains 

def main_minmax_vs_minmax():
    print("\nMINMAX VS MINMAX RUNNING")
    
    # ***** MINIMAX  VS  MINIMAX ********* 
    AGENT_vs_AGENT("Minimax",2,"Minimax",2)
    AGENT_vs_AGENT("Minimax",2,"Minimax",4)
    AGENT_vs_AGENT("Minimax",2,"Minimax",5)

    AGENT_vs_AGENT("Minimax",4,"Minimax",4)
    AGENT_vs_AGENT("Minimax",4,"Minimax",5)

    AGENT_vs_AGENT("Minimax",5,"Minimax",5)
    save_statistics("MINMAX_vs_MINMAX_results.json")
    
    print("\nMINMAX VS MINMAX SAVED")

def main_minmax_vs_exp():
    print("\nMINMAX VS EXP RUNNING")
    
    # ***** MINIMAX  VS  EXP ********* 
    AGENT_vs_AGENT("Minimax",2,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",2,"Expectimax",4)
    AGENT_vs_AGENT("Minimax",2,"Expectimax",6)

    AGENT_vs_AGENT("Minimax",4,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",4,"Expectimax",4)
    AGENT_vs_AGENT("Minimax",4,"Expectimax",6)

    AGENT_vs_AGENT("Minimax",5,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",5,"Expectimax",4)
    AGENT_vs_AGENT("Minimax",5,"Expectimax",6)

    save_statistics("MINMAX_vs_EXP_results.json")
    
    print("\nMINMAX VS EXP SAVED")

def main_minmax_vs_mcts():
    print("\nMINMAX VS MCTS")
    
    # ***** MINIMAX  VS  MCTS ********* 
    AGENT_vs_AGENT("Minimax",2,"MCTS",100)
    AGENT_vs_AGENT("Minimax",2,"MCTS",1000)
    AGENT_vs_AGENT("Minimax",2,"MCTS",2000)

    AGENT_vs_AGENT("Minimax",4,"MCTS",100)
    AGENT_vs_AGENT("Minimax",4,"MCTS",1000)
    AGENT_vs_AGENT("Minimax",4,"MCTS",2000)

    AGENT_vs_AGENT("Minimax",5,"MCTS",100)
    AGENT_vs_AGENT("Minimax",5,"MCTS",1000)
    AGENT_vs_AGENT("Minimax",5,"MCTS",2000)

    save_statistics("MINMAX_vs_MCTS_results.json")
    
    print("\nMINMAX VS MCTS SAVED")

def main_minmax_vs_ql():
    print("\nMINMAX VS QL")
    
    # ***** MINIMAX  VS  QL ********* 
    AGENT_vs_AGENT("Minimax",2,"Q-Learning",100)
    AGENT_vs_AGENT("Minimax",2,"Q-Learning",1000)
    AGENT_vs_AGENT("Minimax",2,"Q-Learning",2000)

    AGENT_vs_AGENT("Minimax",4,"Q-Learning",100)
    AGENT_vs_AGENT("Minimax",4,"Q-Learning",1000)
    AGENT_vs_AGENT("Minimax",4,"Q-Learning",2000)

    AGENT_vs_AGENT("Minimax",5,"Q-Learning",100)
    AGENT_vs_AGENT("Minimax",5,"Q-Learning",1000)
    AGENT_vs_AGENT("Minimax",5,"Q-Learning",2000)

    save_statistics("MINMAX_vs_QL_results.json")
    
    print("\nMINMAX VS QL SAVED")

#MCTS + QL vs ALL mains 

def main_mcts_vs_mcts():
    print("\nMCTS VS MCTS")
    
    # ***** MCTS  VS  MCTS ********* 
    AGENT_vs_AGENT("MCTS",100,"MCTS",100)
    AGENT_vs_AGENT("MCTS",100,"MCTS",1000)
    AGENT_vs_AGENT("MCTS",100,"MCTS",2000)

    AGENT_vs_AGENT("MCTS",1000,"MCTS",1000)
    AGENT_vs_AGENT("MCTS",1000,"MCTS",2000)

    AGENT_vs_AGENT("MCTS",2000,"MCTS",2000)

    save_statistics("MCTS_vs_MCTS_results.json")
    
    print("\nMCTSVS MCTS SAVED")

def main_mcts_vs_ql():
    print("\nMCTS VS QL")
    
    # ***** MCTS  VS  QL ********* 
    AGENT_vs_AGENT("MCTS",100,"Q-Learning",100)
    AGENT_vs_AGENT("MCTS",100,"Q-Learning",1000)
    AGENT_vs_AGENT("MCTS",100,"Q-Learning",2000)

    AGENT_vs_AGENT("MCTS",1000,"Q-Learning",100)
    AGENT_vs_AGENT("MCTS",1000,"Q-Learning",1000)
    AGENT_vs_AGENT("MCTS",1000,"Q-Learning",2000)

    AGENT_vs_AGENT("MCTS",2000,"Q-Learning",100)
    AGENT_vs_AGENT("MCTS",2000,"Q-Learning",1000)
    AGENT_vs_AGENT("MCTS",2000,"Q-Learning",2000)

    save_statistics("MCTS_vs_QL_results.json")
    
    print("\nMCTS VS QL SAVED")

def main_ql_vs_ql():
    print("\nQL VS QL")
    
    # ***** MCTS  VS  QL ********* 
    AGENT_vs_AGENT("Q-Learning",100,"Q-Learning",100)
    AGENT_vs_AGENT("Q-Learning",100,"Q-Learning",1000)
    AGENT_vs_AGENT("Q-Learning",100,"Q-Learning",2000)

    AGENT_vs_AGENT("Q-Learning",1000,"Q-Learning",1000)
    AGENT_vs_AGENT("Q-Learning",1000,"Q-Learning",2000)

    AGENT_vs_AGENT("Q-Learning",2000,"Q-Learning",2000)

    save_statistics("QL_vs_QL_results.json")
    
    print("\nQL VS QL SAVED")


if __name__ == '__main__':
    p1 = multiprocessing.Process(target=main_ab_vs_ab)
    p2 = multiprocessing.Process(target=main_ab_vs_minmax)
    #p3 = multiprocessing.Process(target=main_ab_vs_exp)
    #p4 = multiprocessing.Process(target=main_ab_vs_mcts)
    #p5 = multiprocessing.Process(target=main_ab_vs_ql)

    #p6 = multiprocessing.Process(target=main_minmax_vs_minmax)
    #p7 = multiprocessing.Process(target=main_minmax_vs_exp)
    #p8 = multiprocessing.Process(target=main_minmax_vs_mcts)
    #p9 = multiprocessing.Process(target=main_minmax_vs_ql)

    #p10 = multiprocessing.Process(target=main_mcts_vs_mcts)
    #p11 = multiprocessing.Process(target=main_mcts_vs_ql)
    #p12 = multiprocessing.Process(target=main_ql_vs_ql)

    p1.start()
    p2.start()
    #p3.start()

    p1.join()
    p2.join()
    #p3.join()

