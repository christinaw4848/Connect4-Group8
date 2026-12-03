"""
This is a stats runner file that saves AI vs AI statistics in Connect4. 
It allows you to run multiple configurations of AI agents against each other, collect statistics, and save the results to JSON files.
Assumes Q-Learning agent has been trained and the Q-table is available for use.

"""

#import the agents
import Connect4AB
import Connect4Minimax
import Connect4Expectimax
import Connect4MCTS
import Connect4QL

#for running several main functions at the same time
import multiprocessing

#import the board
import Board

#import json for writing results to files
import json

#STATISTICS FOR ALL RUNS
MASTER_STATS = []

#NUMBER OF GAMES PLAYED PER CONFIG (must be even for equal first-move advantage games)
GAMES_PLAYED = 30

# **** RESULTS CONFIGURATION ******

#function to save and write configurations to json files
def save_statistics(filename):

    #write it to the json file
    with open(filename, "w") as file:
        json.dump(MASTER_STATS, file, indent=4)

    #notify user
    print("Statistics saved to", filename)

    #clear the main stats once written to the file 
    MASTER_STATS.clear()

#setter for statistics
def set_stats(agent_1,metric_1,agent_2,metric_2,games_played=GAMES_PLAYED):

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

#function to update the statistics at the end of a game
def game_over_stats(winner,curr_stats,agent_1_player):

    # 3 means the game ended in a draw
    if winner == 3:
        #notify user
        print("DRAW")

        #update draw stats for both agents
        curr_stats["agent_1"]["draws"] += 1
        curr_stats["agent_2"]["draws"] += 1

    #if the game did not end in a draw....
    else:

        # did the first agent win?
        if winner == agent_1_player:

            #update the stats accordingly
            curr_stats["agent_1"]["wins"] += 1
            curr_stats["agent_2"]["losses"] += 1
            print("Agent 1 wins!")

        #did the second agent win?
        else:

            #update the stats accordingly
            curr_stats["agent_2"]["wins"] += 1
            curr_stats["agent_1"]["losses"] += 1
            print("Agent 2 wins!")

        # did the starting player win (player that had the first move)?
        if winner == 0:
            curr_stats["starting_position"]["first_player_wins"] += 1

    #calculate the averages for the current configuration after each game
    curr_stats = calculate_config_averages(curr_stats,GAMES_PLAYED)

#choose which algorithm is playing + make the move
def algorithm_make_move(algorithm,agent,metric,curr_stats,turn,board,STAT):
    
    #determine which algorithm to use for the current move
    match algorithm:
        case "Alpha-Beta":

            # Play a move using alpha_beta, and return the new board
            board = Connect4AB.move_board_alpha_beta(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4AB.get_alpha_beta_stats().copy()

        case "Minimax":

            # Play a move using minimax, and return the new board
            board = Connect4Minimax.move_board_minimax(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4Minimax.get_minimax_stats().copy()
   
        case "Expectimax":
           
            # Play a move using expectimax, and return the new board
            board = Connect4Expectimax.move_board_expectimax(board,turn,metric)
            # Get the statistcs for the current move
            move_stats = Connect4Expectimax.get_exp_stats().copy()
   
        case "MCTS":

            # Play a move using MCTS, and return the new board
            board = Connect4MCTS.move_board_mcts(board,turn,metric)
            # Get the statistcs for the current move
            move_stats = Connect4MCTS.get_stats().copy()

   
        case "Q-Learning":
           
            # Play a move using q-learning, and return the new board
            board = Connect4QL.move_board_ql(board,turn,metric)
            # Get the statistcs for the current move
            move_stats = Connect4QL.get_stats().copy()

        #algorithm not recognized
        case _:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        
    #if statistics are needed...
    if STAT:
        # update the current agent's statistics
        update_runtime_ply(curr_stats,move_stats,agent)

    #return the updated board after the move
    return board;

#run a game between two agents with specified algorithms and metrics
def AGENT_vs_AGENT(algorithm_1,metric_1,algorithm_2,metric_2):

    # statistics for the current configuration of agents and metrics
    curr_config_stats = set_stats(algorithm_1,metric_1,algorithm_2,metric_2,)

    # notify user of the current configuration being played
    print("\n\n",algorithm_1,": ",metric_1," VS ",algorithm_2,": ",metric_2,)

    # play for GAMES_PLAYED games
    for game in range(GAMES_PLAYED):

        # agent_1 starts (is Player 1 = 0) in games 0, 2, 4 (even games)
        # agent_2 starts (is Player 1 = 0) in games 1, 3, 5 (odd games)
        agent_1_player = game % 2

        #make the board
        board = Board.create_board()

        # keep track of who's turn it currently is
        turn = 0 

        #Notify user of the current game number
        print("\nGame", game + 1)

        #while the game is not over...
        while (Board.check_win_draw(board) == 2):

            #determine which agent's turn it is and make the move accordingly
            if turn == agent_1_player:
                board = algorithm_make_move(algorithm_1,"agent_1",metric_1,curr_config_stats,turn,board,True)
            else:
                board = algorithm_make_move(algorithm_2,"agent_2",metric_2,curr_config_stats,turn,board,True)
            
            # Switch turns
            turn = Board.get_turn(turn)

        #Game is now over; check who won!
        winner = Board.check_win_draw(board)

        #update the statistics for the current configuration based on the winner of the game
        game_over_stats(winner,curr_config_stats,agent_1_player)

    #Append to the master statistics list
    MASTER_STATS.append(curr_config_stats)

#calculate all the configuration averages
def calculate_config_averages(curr_stats,games_played):

    #for both agents...
    for agent in ["agent_1", "agent_2"]:

        #get the current stats of the agent
        stats = curr_stats[agent]

        #calculate win rate: (#wins/ #games played x 100)
        stats["win_rate"] = (stats["wins"] / games_played) * 100

        #calculate average runtime:(total_runtime for the agent/ #games played)
        stats["average_runtime"] = stats["total_runtime"] / games_played

        #calculate average plies: (total_plies for the agent/ #games played)
        stats["average_plies"] = stats["total_plies"] / games_played

    #calculate win rate for first move: (#wins/ #games played x 100)
    curr_stats["starting_position"]["first_player_win_rate"] = (curr_stats["starting_position"]["first_player_wins"]/ games_played) * 100

    #return the updated stats with all the averages calculated
    return curr_stats


# ******** MAIN FUNCTIONS **********

#Alpha-beta metric: 2,4,5
#Minimax metric: 2,4,5
#Expectimax metric: 2,3,4
#MCTS: 100,200,500
#QL: 500,1000,2000
 

#main function for running Alpha-Beta vs Alpha-Beta
def main_ab_vs_ab():

    # ***** AB  VS  AB ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",4)
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",5)

    AGENT_vs_AGENT("Alpha-Beta",4,"Alpha-Beta",4)
    AGENT_vs_AGENT("Alpha-Beta",4,"Alpha-Beta",5)

    AGENT_vs_AGENT("Alpha-Beta",5,"Alpha-Beta",5)

    #save the statistics to a json file
    save_statistics("AB_vs_AB_results.json")

#main function for running Alpha-Beta vs Minimax
def main_ab_vs_minmax():

    # ***** AB  VS  MINIMAX ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Minimax",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Minimax",4)
    AGENT_vs_AGENT("Alpha-Beta",2,"Minimax",5)

    AGENT_vs_AGENT("Alpha-Beta",4,"Minimax",2)
    AGENT_vs_AGENT("Alpha-Beta",4,"Minimax",4)
    AGENT_vs_AGENT("Alpha-Beta",4,"Minimax",5)

    AGENT_vs_AGENT("Alpha-Beta",5,"Minimax",2)
    AGENT_vs_AGENT("Alpha-Beta",5,"Minimax",4)
    AGENT_vs_AGENT("Alpha-Beta",5,"Minimax",5)

    #save the statistics to a json file
    save_statistics("AB_vs_MINMAX_results.json")

#main function for running Alpha-Beta vs Expectimax
def main_ab_vs_exp():

    # ***** AB  VS  EXP ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Expectimax",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Expectimax",3)
    AGENT_vs_AGENT("Alpha-Beta",2,"Expectimax",4)

    AGENT_vs_AGENT("Alpha-Beta",4,"Expectimax",2)
    AGENT_vs_AGENT("Alpha-Beta",4,"Expectimax",3)
    AGENT_vs_AGENT("Alpha-Beta",4,"Expectimax",4)

    AGENT_vs_AGENT("Alpha-Beta",5,"Expectimax",2)
    AGENT_vs_AGENT("Alpha-Beta",5,"Expectimax",3)
    AGENT_vs_AGENT("Alpha-Beta",5,"Expectimax",4)

    #save the statistics to a json file
    save_statistics("AB_vs_EXP_results.json")

#main function for running Alpha-Beta vs MCTS
def main_ab_vs_mcts():
    
    # ***** AB  VS  MCTS ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"MCTS",100)
    AGENT_vs_AGENT("Alpha-Beta",2,"MCTS",200)
    AGENT_vs_AGENT("Alpha-Beta",2,"MCTS",500)

    AGENT_vs_AGENT("Alpha-Beta",4,"MCTS",100)
    AGENT_vs_AGENT("Alpha-Beta",4,"MCTS",200)
    AGENT_vs_AGENT("Alpha-Beta",4,"MCTS",500)

    AGENT_vs_AGENT("Alpha-Beta",5,"MCTS",100)
    AGENT_vs_AGENT("Alpha-Beta",5,"MCTS",200)
    AGENT_vs_AGENT("Alpha-Beta",5,"MCTS",500)

    #save the statistics to a json file
    save_statistics("AB_vs_MCTS_results.json")

#main function for running Alpha-Beta vs Q-Learning
def main_ab_vs_ql():

    # ***** AB  VS  QL ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Q-Learning",500)
    AGENT_vs_AGENT("Alpha-Beta",2,"Q-Learning",1000)
    AGENT_vs_AGENT("Alpha-Beta",2,"Q-Learning",2000)

    AGENT_vs_AGENT("Alpha-Beta",4,"Q-Learning",500)
    AGENT_vs_AGENT("Alpha-Beta",4,"Q-Learning",1000)
    AGENT_vs_AGENT("Alpha-Beta",4,"Q-Learning",2000)

    AGENT_vs_AGENT("Alpha-Beta",5,"Q-Learning",500)
    AGENT_vs_AGENT("Alpha-Beta",5,"Q-Learning",1000)
    AGENT_vs_AGENT("Alpha-Beta",5,"Q-Learning",2000)

    #save the statistics to a json file
    save_statistics("AB_vs_QL_results.json")

#main function for running Minimax vs Minimax
def main_minmax_vs_minmax():

    # ***** MINIMAX  VS  MINIMAX ********* 
    AGENT_vs_AGENT("Minimax",2,"Minimax",2)
    AGENT_vs_AGENT("Minimax",2,"Minimax",4)
    AGENT_vs_AGENT("Minimax",2,"Minimax",5)

    AGENT_vs_AGENT("Minimax",4,"Minimax",4)
    AGENT_vs_AGENT("Minimax",4,"Minimax",5)

    AGENT_vs_AGENT("Minimax",5,"Minimax",5)

    #save the statistics to a json file
    save_statistics("MINMAX_vs_MINMAX_results.json")

#main function for running Minimax vs Expectimax
def main_minmax_vs_exp():

    # ***** MINIMAX  VS  EXP ********* 
    AGENT_vs_AGENT("Minimax",2,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",2,"Expectimax",3)
    AGENT_vs_AGENT("Minimax",2,"Expectimax",4)

    AGENT_vs_AGENT("Minimax",4,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",4,"Expectimax",3)
    AGENT_vs_AGENT("Minimax",4,"Expectimax",4)

    AGENT_vs_AGENT("Minimax",5,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",5,"Expectimax",3)
    AGENT_vs_AGENT("Minimax",5,"Expectimax",4)

    #save the statistics to a json file
    save_statistics("MINMAX_vs_EXP_results.json")
    
#main function for running Minimax vs MCTS
def main_minmax_vs_mcts():

    # ***** MINIMAX  VS  MCTS ********* 
    AGENT_vs_AGENT("Minimax",2,"MCTS",100)
    AGENT_vs_AGENT("Minimax",2,"MCTS",200)
    AGENT_vs_AGENT("Minimax",2,"MCTS",500)

    AGENT_vs_AGENT("Minimax",4,"MCTS",100)
    AGENT_vs_AGENT("Minimax",4,"MCTS",200)
    AGENT_vs_AGENT("Minimax",4,"MCTS",500)

    AGENT_vs_AGENT("Minimax",5,"MCTS",100)
    AGENT_vs_AGENT("Minimax",5,"MCTS",200)
    AGENT_vs_AGENT("Minimax",5,"MCTS",500)

    #save the statistics to a json file
    save_statistics("MINMAX_vs_MCTS_results.json")

#main function for running Minimax vs Q-Learning   
def main_minmax_vs_ql():
    
    # ***** MINIMAX  VS  QL ********* 
    AGENT_vs_AGENT("Minimax",2,"Q-Learning",500)
    AGENT_vs_AGENT("Minimax",2,"Q-Learning",1000)
    AGENT_vs_AGENT("Minimax",2,"Q-Learning",2000)

    AGENT_vs_AGENT("Minimax",4,"Q-Learning",500)
    AGENT_vs_AGENT("Minimax",4,"Q-Learning",1000)
    AGENT_vs_AGENT("Minimax",4,"Q-Learning",2000)

    AGENT_vs_AGENT("Minimax",5,"Q-Learning",500)
    AGENT_vs_AGENT("Minimax",5,"Q-Learning",1000)
    AGENT_vs_AGENT("Minimax",5,"Q-Learning",2000)

    #save the statistics to a json file
    save_statistics("MINMAX_vs_QL_results.json")

#main function for running Expectimax vs Expectimax
def main_exp_vs_exp():

    # ***** EXP  VS  EXP ********* 
    AGENT_vs_AGENT("Expectimax",2,"Expectimax",2)
    AGENT_vs_AGENT("Expectimax",2,"Expectimax",3)
    AGENT_vs_AGENT("Expectimax",2,"Expectimax",4)

    AGENT_vs_AGENT("Expectimax",3,"Expectimax",3)
    AGENT_vs_AGENT("Expectimax",3,"Expectimax",4)

    AGENT_vs_AGENT("Expectimax",4,"Expectimax",4)

    #save the statistics to a json file
    save_statistics("EXP_vs_EXP_results.json")
    
#main function for running Expectimax vs MCTS
def main_exp_vs_mcts():
    
    # ***** EXP  VS  EXP ********* 
    AGENT_vs_AGENT("Expectimax",2,"MCTS",100)
    AGENT_vs_AGENT("Expectimax",2,"MCTS",200)
    AGENT_vs_AGENT("Expectimax",2,"MCTS",500)

    AGENT_vs_AGENT("Expectimax",3,"MCTS",100)
    AGENT_vs_AGENT("Expectimax",3,"MCTS",200)
    AGENT_vs_AGENT("Expectimax",3,"MCTS",500)

    AGENT_vs_AGENT("Expectimax",4,"MCTS",100)
    AGENT_vs_AGENT("Expectimax",4,"MCTS",200)
    AGENT_vs_AGENT("Expectimax",4,"MCTS",500)

    #save the statistics to a json file
    save_statistics("EXP_vs_MCTS_results.json")

#main function for running Expectimax vs Q-Learning
def main_exp_vs_ql():

    # ***** EXP  VS  QL ********* 
    AGENT_vs_AGENT("Expectimax",2,"Q-Learning",500)
    AGENT_vs_AGENT("Expectimax",2,"Q-Learning",1000)
    AGENT_vs_AGENT("Expectimax",2,"Q-Learning",2000)

    AGENT_vs_AGENT("Expectimax",3,"Q-Learning",500)
    AGENT_vs_AGENT("Expectimax",3,"Q-Learning",1000)
    AGENT_vs_AGENT("Expectimax",3,"Q-Learning",2000)

    AGENT_vs_AGENT("Expectimax",4,"Q-Learning",500)
    AGENT_vs_AGENT("Expectimax",4,"Q-Learning",1000)
    AGENT_vs_AGENT("Expectimax",4,"Q-Learning",2000)

    #save the statistics to a json file
    save_statistics("EXP_vs_QL_results.json")
    
#main function for running MCTS vs MCTS
def main_mcts_vs_mcts():
    
    # ***** MCTS  VS  MCTS ********* 
    AGENT_vs_AGENT("MCTS",100,"MCTS",100)
    AGENT_vs_AGENT("MCTS",100,"MCTS",200)
    AGENT_vs_AGENT("MCTS",100,"MCTS",500)

    AGENT_vs_AGENT("MCTS",200,"MCTS",200)
    AGENT_vs_AGENT("MCTS",200,"MCTS",500)

    AGENT_vs_AGENT("MCTS",500,"MCTS",500)

    #save the statistics to a json file
    save_statistics("MCTS_vs_MCTS_results.json")
    
#main function for running MCTS vs Q-Learning
def main_mcts_vs_ql():
    
    # ***** MCTS  VS  QL ********* 
    AGENT_vs_AGENT("MCTS",100,"Q-Learning",500)
    AGENT_vs_AGENT("MCTS",100,"Q-Learning",1000)
    AGENT_vs_AGENT("MCTS",100,"Q-Learning",2000)

    AGENT_vs_AGENT("MCTS",200,"Q-Learning",500)
    AGENT_vs_AGENT("MCTS",200,"Q-Learning",1000)
    AGENT_vs_AGENT("MCTS",200,"Q-Learning",2000)

    AGENT_vs_AGENT("MCTS",500,"Q-Learning",500)
    AGENT_vs_AGENT("MCTS",500,"Q-Learning",1000)
    AGENT_vs_AGENT("MCTS",500,"Q-Learning",2000)

    #save the statistics to a json file
    save_statistics("MCTS_vs_QL_results.json")

#main function for running Q-Learning vs Q-Learning
def main_ql_vs_ql():

    # ***** MCTS  VS  QL ********* 
    AGENT_vs_AGENT("Q-Learning",500,"Q-Learning",500)
    AGENT_vs_AGENT("Q-Learning",500,"Q-Learning",1000)
    AGENT_vs_AGENT("Q-Learning",500,"Q-Learning",2000)

    AGENT_vs_AGENT("Q-Learning",1000,"Q-Learning",1000)
    AGENT_vs_AGENT("Q-Learning",1000,"Q-Learning",2000)

    AGENT_vs_AGENT("Q-Learning",2000,"Q-Learning",2000)

    #save the statistics to a json file
    save_statistics("QL_vs_QL_results.json")


# ******** MAIN **********

#main to execute games + save statistics
if __name__ == '__main__': 

    #run all the main functions in parallel using multiprocessing
    p1 = multiprocessing.Process(target=main_ab_vs_ab)
    p2 = multiprocessing.Process(target=main_ab_vs_minmax)
    p3 = multiprocessing.Process(target=main_ab_vs_exp)
    p4 = multiprocessing.Process(target=main_ab_vs_mcts)
    p5 = multiprocessing.Process(target=main_ab_vs_ql)
    p6 = multiprocessing.Process(target=main_minmax_vs_minmax)
    p7 = multiprocessing.Process(target=main_minmax_vs_exp)
    p8 = multiprocessing.Process(target=main_minmax_vs_mcts)
    p9 = multiprocessing.Process(target=main_minmax_vs_ql)
    p10 = multiprocessing.Process(target=main_exp_vs_exp)
    p11 = multiprocessing.Process(target=main_exp_vs_mcts)
    p12 = multiprocessing.Process(target=main_exp_vs_ql)
    p13 = multiprocessing.Process(target=main_mcts_vs_mcts)
    p14 = multiprocessing.Process(target=main_mcts_vs_ql)
    p15 = multiprocessing.Process(target=main_ql_vs_ql)

    #start all the processes
    p1.start()
    p2.start()
    p3.start()
    p4.start()
    p5.start()
    p6.start()
    p7.start()
    p8.start()
    p9.start()
    p10.start()
    p11.start()
    p12.start()
    p13.start()
    p14.start()
    p15.start()

    #wait for all the processes to finish
    p1.join()
    p2.join()
    p3.join()
    p4.join()
    p5.join()
    p6.join()
    p7.join()
    p8.join()
    p9.join()
    p10.join()
    p11.join()
    p12.join()
    p13.join()
    p14.join()
    p15.join()