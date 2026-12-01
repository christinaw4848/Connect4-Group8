#necessary imports

#import the agents
import Connect4AB
import Connect4Minimax
import Connect4Expectimax
import Connect4MCTS
import Connect4QL

#Run several at the same time
import multiprocessing


#import the board
import Board

#import json cause we gonna be writing stuff to files
import json

#STATISTICS FOR ALL RUNS
MASTER_STATS = []

#NUMBER OF GAMES PLAYED PER CONFIG (must be even for equal first-move advantage games)
GAMES_PLAYED = 30


# *** TESTING TIME BABYYYYY ******

#function to save and write configs to json files
def save_statistics(filename):

    #write it to the json file
    with open(filename, "w") as file:
        json.dump(MASTER_STATS, file, indent=4)

    #notify user
    print("Statistics saved to", filename)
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

#Unfinished
def game_over_stats(winner,curr_stats,agent_1_player):

    # 3 means its a draw
    if winner == 3:
        print("DRAW")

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
            print("Agent 1 wins!")


        #did the second agent win
        else:
            #update the stats
            curr_stats["agent_2"]["wins"] += 1
            curr_stats["agent_1"]["losses"] += 1
            print("Agent 2 wins!")

        # did the starting player win?
        if winner == 0:
            curr_stats["starting_position"]["first_player_wins"] += 1

    #calculate the averges
    curr_stats = calculate_config_averages(curr_stats,GAMES_PLAYED)

#choose which algorithm + make the move
def algorithm_make_move(algorithm,agent,metric,curr_stats,turn,board):

    match algorithm:
        case "Alpha-Beta":

            # Do a move using alpha_beta, and returns the new board
            board = Connect4AB.move_board_alpha_beta(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4AB.get_alpha_beta_stats().copy()

        case "Minimax":

            # Do a move using minimax, and returns the new board
            board = Connect4Minimax.move_board_minimax(board, turn, metric)
            # Get the statistcs for the current move
            move_stats = Connect4Minimax.get_minimax_stats().copy()
   
        case "Expectimax":
           
            # Do a move using expectimax, and returns the new board
            board = Connect4Expectimax.move_board_expectimax(board,turn,metric)

            # Get the statistcs for the current move
            move_stats = Connect4Expectimax.get_exp_stats().copy()
   
        case "MCTS":

            # Do a move using q-learning, and returns the new board
            board = Connect4MCTS.move_board_mcts(board,turn,metric)

            # Get the statistcs for the current move
            move_stats = Connect4MCTS.get_stats().copy()

   
        case "Q-Learning":
           
            # Do a move using q-learning, and returns the new board
            board = Connect4QL.move_board_ql(board,turn,metric)

            # Get the statistcs for the current move
            move_stats = Connect4QL.get_stats().copy()

        case _:
            raise ValueError(f"Dunno algorithm: {algorithm}")

    # update the current agent's statistics
    update_runtime_ply(curr_stats,move_stats,agent)

    return board;

#Run alpha_beta VS alpha_beta, alternate turns
def AGENT_vs_AGENT(algorithm_1,metric_1,algorithm_2,metric_2):

    # statistics for the current config  (currently empty, except for config)
    curr_config_stats = set_stats(algorithm_1,metric_1,algorithm_2,metric_2,GAMES_PLAYED)

    # print out the config cause this gets confusing fast
    print("\n\n",algorithm_1,": ",metric_1," VS ",algorithm_2,": ",metric_2,)

    # play for # games
    for game in range(GAMES_PLAYED):

        # agent_1 starts (is Player 1 = 0) in games 0, 2, 4
        # agent_2 starts (is Player 1 = 0) in games 1, 3, 5
        agent_1_player = game % 2

        #make the board
        board = Board.create_board()

        # keep track of who's turn it currently is
        turn = 0 

        #What game we at babyyyy
        print("\nGame", game + 1)

        #while continuing and not draww....
        while (Board.check_win_draw(board) == 2):

            #Agent_1 is firsttt
            if turn == agent_1_player:
                board = algorithm_make_move(algorithm_1,"agent_1",metric_1,curr_config_stats,turn,board)
            else:
                board = algorithm_make_move(algorithm_2,"agent_2",metric_2,curr_config_stats,turn,board)
            
            # Switch turns
            turn = Board.get_turn(turn)

        #Game is now over~ Check who won!
        winner = Board.check_win_draw(board)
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


# ******** MAIN **********

#Alpha-beta metric: 2,4,5
#Minimax metric: 2,4,5
#Expectimax metric: 2,3,4
#MCTS: 100,200,500
#QL: 500,1000,2000

#Alba-beta vs ALL mains 

def main_ab_vs_ab():

    print("\nAB VS AB RUNNING")

    # ***** AB  VS  AB ********* 
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",2)
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",4)
    AGENT_vs_AGENT("Alpha-Beta",2,"Alpha-Beta",5)

    AGENT_vs_AGENT("Alpha-Beta",4,"Alpha-Beta",4)
    AGENT_vs_AGENT("Alpha-Beta",4,"Alpha-Beta",5)

    AGENT_vs_AGENT("Alpha-Beta",5,"Alpha-Beta",5)
    save_statistics("AB_vs_AB_results.json")

    print("\nAB VS AB SAVED")

def main_ab_vs_minmax():
    print("\nAB VS MINMAX RUNNING")
    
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

    save_statistics("AB_vs_MINMAX_results.json")

    print("\nAB VS MINMAX SAVED")

def main_ab_vs_exp():
    print("\nAB VS EXP RUNNING")
    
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

    save_statistics("AB_vs_EXP_results.json")

    print("\nAB VS EXP SAVED")

def main_ab_vs_mcts():
    print("\nAB VS MCTS RUNNING")
    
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

    save_statistics("AB_vs_MCTS_results.json")

    print("\nAB VS MCTS SAVED")

def main_ab_vs_ql():

    print("\nAB VS QL RUNNING")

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
    AGENT_vs_AGENT("Minimax",2,"Expectimax",3)
    AGENT_vs_AGENT("Minimax",2,"Expectimax",4)

    AGENT_vs_AGENT("Minimax",4,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",4,"Expectimax",3)
    AGENT_vs_AGENT("Minimax",4,"Expectimax",4)

    AGENT_vs_AGENT("Minimax",5,"Expectimax",2)
    AGENT_vs_AGENT("Minimax",5,"Expectimax",3)
    AGENT_vs_AGENT("Minimax",5,"Expectimax",4)

    save_statistics("MINMAX_vs_EXP_results.json")
    
    print("\nMINMAX VS EXP SAVED")

def main_minmax_vs_mcts():
    print("\nMINMAX VS MCTS")
    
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

    save_statistics("MINMAX_vs_MCTS_results.json")
    
    print("\nMINMAX VS MCTS SAVED")

def main_minmax_vs_ql():
    print("\nMINMAX VS QL")
    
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

    save_statistics("MINMAX_vs_QL_results.json")
    
    print("\nMINMAX VS QL SAVED")

#Expectimax vs All mains 

def main_exp_vs_exp():
    print("\nEXP VS EXP RUNNING")
    
    # ***** EXP  VS  EXP ********* 
    AGENT_vs_AGENT("Expectimax",2,"Expectimax",2)
    AGENT_vs_AGENT("Expectimax",2,"Expectimax",3)
    AGENT_vs_AGENT("Expectimax",2,"Expectimax",4)

    AGENT_vs_AGENT("Expectimax",3,"Expectimax",3)
    AGENT_vs_AGENT("Expectimax",3,"Expectimax",4)

    AGENT_vs_AGENT("Expectimax",4,"Expectimax",4)

    save_statistics("EXP_vs_EXP_results.json")
    
    print("\nEXP VS EXP SAVED")

def main_exp_vs_mcts():
    print("\nEXP VS MCTS RUNNING")
    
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

    save_statistics("EXP_vs_MCTS_results.json")
    
    print("\nEXP VS MCTS SAVED")

def main_exp_vs_ql():
    print("\nEXP VS QL RUNNING")
    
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

    save_statistics("EXP_vs_QL_results.json")
    
    print("\nEXP VS QL SAVED")

#MCTS + QL vs ALL mains 

def main_mcts_vs_mcts():
    print("\nMCTS VS MCTS")
    
    # ***** MCTS  VS  MCTS ********* 
    AGENT_vs_AGENT("MCTS",100,"MCTS",100)
    AGENT_vs_AGENT("MCTS",100,"MCTS",200)
    AGENT_vs_AGENT("MCTS",100,"MCTS",500)

    AGENT_vs_AGENT("MCTS",200,"MCTS",200)
    AGENT_vs_AGENT("MCTS",200,"MCTS",500)

    AGENT_vs_AGENT("MCTS",500,"MCTS",500)

    save_statistics("MCTS_vs_MCTS_results.json")
    
    print("\nMCTSVS MCTS SAVED")

def main_mcts_vs_ql():
    print("\nMCTS VS QL")
    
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

    save_statistics("MCTS_vs_QL_results.json")
    
    print("\nMCTS VS QL SAVED")

def main_ql_vs_ql():
    print("\nQL VS QL")
    
    # ***** MCTS  VS  QL ********* 
    AGENT_vs_AGENT("Q-Learning",500,"Q-Learning",500)
    AGENT_vs_AGENT("Q-Learning",500,"Q-Learning",1000)
    AGENT_vs_AGENT("Q-Learning",500,"Q-Learning",2000)

    AGENT_vs_AGENT("Q-Learning",1000,"Q-Learning",1000)
    AGENT_vs_AGENT("Q-Learning",1000,"Q-Learning",2000)

    AGENT_vs_AGENT("Q-Learning",2000,"Q-Learning",2000)

    save_statistics("QL_vs_QL_results.json")
    
    print("\nQL VS QL SAVED")

if __name__ == '__main__': 
    #AB
    
    p1 = multiprocessing.Process(target=main_ab_vs_ab)
    p2 = multiprocessing.Process(target=main_ab_vs_minmax)
    p3 = multiprocessing.Process(target=main_ab_vs_exp)
    p4 = multiprocessing.Process(target=main_ab_vs_mcts)
    p5 = multiprocessing.Process(target=main_ab_vs_ql)

    #MINMAX

    p6 = multiprocessing.Process(target=main_minmax_vs_minmax)
    p7 = multiprocessing.Process(target=main_minmax_vs_exp)
    p8 = multiprocessing.Process(target=main_minmax_vs_mcts)
    p9 = multiprocessing.Process(target=main_minmax_vs_ql)
    
    #EXP

    p10 = multiprocessing.Process(target=main_exp_vs_exp)
    p11 = multiprocessing.Process(target=main_exp_vs_mcts)
    p12 = multiprocessing.Process(target=main_exp_vs_ql)

    #MCTS

    p13 = multiprocessing.Process(target=main_mcts_vs_mcts)
    p14 = multiprocessing.Process(target=main_mcts_vs_ql)

    #QL

    p15 = multiprocessing.Process(target=main_ql_vs_ql)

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
