import Connect4AB
import Connect4MCTS
import Board
import time

# *** TESTING TIME BABYYYYY ******

#Run alpha_beta VS alpha_beta, alternate turns
def AB_vs_AB(alpha_beta_depth_1,alpha_beta_depth_2,turn):
    print(alpha_beta_depth_1, " Vs ",alpha_beta_depth_2)

    #Does Alpha_Beta go first (0) or second (1)
    Alpha_beta_player_1 = turn
    #0 always goes first
    turn = 0

    #make the board
    board = Board.create_board()

    #timer!!!
    start_time = time.time()

    #notify user
    if (Alpha_beta_player_1 == 0):
        #Alpha_beta_1 is player 1
        print("\n **** AB1 starts. AB1 is player 1. AB2 is player 2. *****\n")
        
    else:
        #Alpha_beta_1 is player 2
        print("\n **** AB2 starts. AB2 is player 1. AB1 is player 2. ***** \n")
       

    #while continuing and not draww....
    while (Connect4MCTS.checkwin(board) == 2 and not Connect4MCTS.checkdraw(board)):

        # Who's turn is ittt~
        if turn == Alpha_beta_player_1:

            # print out whos turn it is
            #print("__AB1.  ", alpha_beta_depth_1,"____")

            # Alpha-Beta returns a board (with given depth)
            board = Connect4AB.move_board_alpha_beta(board, turn, alpha_beta_depth_1)
            print(Connect4AB.get_alpha_beta_stats())

        else:

            # print out whos turn it is
            #print("__AB2. ", alpha_beta_depth_2,"____")

            # Alpha-Beta returns a board (with given depth)
            board = Connect4AB.move_board_alpha_beta(board, turn, alpha_beta_depth_2)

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

        #Did AB1 player
        if(winner == Alpha_beta_player_1):
            print("\n **** AB1 wins! *****\n")
        else:
            print("\n **** AB2 wins! *****\n")

    # total game duration eto bleh
    print("Game duration:", time.time() - start_time)

#Run MCTS VS alpha_beta, alternate turns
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
        turn = (i%2)
        #3 times each taking turn first (2,2),(2,2)
        AB_vs_AB(2,2,turn)
        
    print("______________________")

    for i in range(6):
        turn = (i%2)
        #3 times each taking turn first (2,4),(4,2)
        AB_vs_AB(2,4,turn)

    print("______________________")
    for i in range(6):
        turn = (i%2)
        #3 times each taking turn first (2,6),(6,2)
        AB_vs_AB(2,6,turn)
        
    print("______________________")
    for i in range(6):
        turn = (i%2)
        #3 times each taking turn first (4,4),(4,4)
        AB_vs_AB(4,4,turn)
    print("______________________")
    for i in range(6):
        turn = (i%2)
        #3 times each taking turn first (4,6),(6,4)
        AB_vs_AB(4,6,turn)
    print("______________________")
    for i in range(6):
        turn = (i%2)
        #3 times each taking turn first (6,6),(6,6)
        AB_vs_AB(6,6,turn)


    # ***** AB  VS MCTS *********

    # MCTS 100 simulations vs AB (2,4,6)
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(100,2,turn)
        
    print("______________________")

    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(100,4,turn)

    print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(100,6,turn)

    # MCTS 1000 simulations vs AB (2,4,6)
        
    print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(1000,2,turn)

        print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(1000,4,turn)

    print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(1000,6,turn)

    # MCTS 2000 simulations vs AB (2,4,6)

    print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(2000,2,turn)


    print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(2000,4,turn)

    print("______________________")
    for i in range(6):
        turn = (i%2)
        MCTS_vs_AB(2000,6,turn)

    

if __name__ == '__main__':
    main()
