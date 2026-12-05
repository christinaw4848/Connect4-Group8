"""

This is a visual games file that plays AI vs AI and Human vs AI games in Connect4. 
This file is modeled from the original baseline code from: https://github.com/captnofdead/Connect4_Game.
It allows you to run multiple configurations of AI agents against each other, and against human players.
    - Human always gets first move for Human vs AI
    - The first agent that is picked gets first move for AI vs AI

Assumes Q-Learning agent has been trained and the Q-table is available for use.

"""

#Necessary imports
import pygame
import copy
import sys
import math

#import other files
import Board
import AIVersusRunner

# Constants for the board
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

#Board rows + cols
Cols = 7
Rows = 6

#function to get the next move from a human player (from mouse click)
def human_player(board, turn, col):
    if not islegal(board, col):
        return board  # column full or invalid, no change
    board_cpy = copy.deepcopy(board)
    i = Board.get_next_open_row(board_cpy, col)
    board_cpy[i][col] = turn  # place the current player's piece
    return board_cpy

#check if a move is legal (i.e. if the top row of the column is empty) 
def islegal(board,col):
    return board[0][col] == 2

# game_driver function for running HUMAN vs AI games
def game_driver(screen, SQAIZE, width, RADIUS, algorithm, agent, metric):

    # notify user of the current configuration being played
    print("\n\nHuman VS ",algorithm,": ",metric,)

    # set up turn, AI (plays second), and board
    AI_PLAYER = 1
    turn = 0
    current_state = Board.create_board()
    #draw the board
    draw_board(current_state, screen, SQAIZE, RADIUS)

    #while no one has won...
    while Board.check_win_draw(current_state) == 2:

        #AI's turn
        if turn == AI_PLAYER:
            #the given AI makes a move + returns the board
            current_state = AIVersusRunner.algorithm_make_move(algorithm,agent,metric,{},turn,current_state,False)
            
            #next turn
            turn = turn ^ 1

            #update the board
            draw_board(current_state, screen, SQAIZE, RADIUS)
            continue

        #Human's turn
        for event in pygame.event.get():
            # track mouse motion (clicking, moving, quiting) and update board
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.MOUSEMOTION:
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQAIZE))
                px = event.pos[0]
                if turn == AI_PLAYER:
                    pygame.draw.circle(screen, RED, (px, int(SQAIZE/2)), RADIUS)
                else:
                    pygame.draw.circle(screen, YELLOW, (px, int(SQAIZE/2)), RADIUS)
            pygame.display.update()
            if event.type == pygame.MOUSEBUTTONDOWN:
                px = event.pos[0]
                col = int(math.floor(px/SQAIZE))

                #make sure the move is legal and turn does not switch unless a move is made
                if 0 <= col < Cols and islegal(current_state, col):
                    #make the move (get the new board)
                    new_state = human_player(current_state, turn, col)
                    #check if the state is new
                    if new_state is not current_state:
                        #update the board, and next turn
                        current_state = new_state
                        turn = turn ^ 1
                        draw_board(current_state, screen, SQAIZE, RADIUS)
    pygame.time.wait(3000)

    #check if win/draw/lose
    win_draw = Board.check_win_draw(current_state)

    #if the Human won...(Player 1)
    if win_draw == 0:
        print("Game over. You won! Congratulations!")

    #if the AI won...(Player 2)
    elif win_draw == 1:
        print("Game over. The AI won.")
    #if draw....
    else:
        print("Game over. Draw!")

#function to draw the board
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
    pygame.display.update()

# function for running AI vs AI games
def agent_vs_agent_game(
    screen,
    SQAIZE,
    RADIUS,
    agent_1,
    metric_1,
    agent_2,
    metric_2,
):
    # notify user of the current configuration being played
    print("\n\n",agent_1,": ",metric_1," VS ",agent_2,": ",metric_2,)

    #get the current state, turn, and draw the board
    current_state = Board.create_board()
    turn = 0
    draw_board(current_state, screen, SQAIZE, RADIUS)

    #keep track of the current agent
    curr_agent = agent_1
    curr_depth = metric_1

    #while the game is ongoing...
    while Board.check_win_draw(current_state) == 2:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()

        #check whose turn it is (Player 1 = agent_1)
        if turn == 0:
            curr_agent = agent_1
            curr_depth = metric_1
        else:
            curr_agent = agent_2
            curr_depth = metric_2

        #the agent makes best move + returns updated board
        current_state = AIVersusRunner.algorithm_make_move(curr_agent,"agent_1",curr_depth,{},turn,current_state,False)

        #redraw updated board + next turn
        draw_board(current_state, screen, SQAIZE, RADIUS)
        turn = turn ^ 1
        pygame.time.wait(250)

    pygame.time.wait(3000)

    #check if win/draw/lose
    win_draw = Board.check_win_draw(current_state)

    #if the first agent won...(Player 1 = agent_1)
    if win_draw == 0:
        print("Game over. Player 1 won! Winner: ",agent_1," ",metric_1)
    #if the second agent won...(Player 2 = agent_2)
    elif win_draw == 1:
        print("Game over. Player 2 won! Winner: ",agent_2," ",metric_2)
    #if it was a draw...
    else:
        print("Game over. Draw!")

#Alpha-beta metric: 2,4,5
#Minimax metric: 2,4,5
#Expectimax metric: 2,3,4
#MCTS: 100,200,500
#QL: 500,1000,2000

#function to get the metric for the given agent
def get_metric(agent):
    #prompt user for metric
    answer = input("Please input metric:").strip()

    #check if the metric is valid for each agent
    match agent:
        case "Expectimax":
            if answer not in ["2", "3", "4"]:
                print("DEFAULT")
                answer = 2
        case "Alpha-Beta" | "Minimax":
            if answer not in ["2", "4", "5"]:
                print("DEFAULT")
                answer = 2
        case "MCTS": 
            if answer not in ["100", "200", "500"]:
                print("DEFAULT")
                answer = 100
        case "Q-Learning":
            if answer not in ["500", "1000", "2000"]:
                print("DEFAULT")
                answer = 1000
        case _:
            print("INVALID INPUT")
            answer = 2
   
    #return the metric
    return int(answer)

#function to get the agent (prompt user response)
def get_agent():
    #default agent
    agent = ["Expectimax",2]

    #prompt user
    answer = input("Please choose an AI:" \
    "\n   1) Expectimax" \
    "\n   2) Alpha-Beta Pruning" \
    "\n   3) Minimax" \
    "\n   4) MCTS" \
    "\n   5) Q-Learning")

    #check for valid answer, and get valid metric according to each agent
    match answer:
        case "1":
            agent[0] = "Expectimax"
            agent[1] = get_metric(agent[0])
        case "2":
            agent[0] = "Alpha-Beta"
            agent[1] = get_metric(agent[0])
        case "3":
            agent[0] = "Minimax"
            agent[1] = get_metric(agent[0])
        case "4": 
            agent[0] = "MCTS"
            agent[1] = get_metric(agent[0])
        case "5":
            agent[0] = "Q-Learning"
            agent[1] = get_metric(agent[0])
        case _:
            print("INVALID INPUT. DEFAULTING TO EXPECTIMAX")
    return agent

# ******** MAIN **********

#main to play AI vs AI and AI vs Human games
def main():

    #check which mode
    AI_VS_AI = True

    #for keeping track of agents (default = expectimax)
    agent_1 = "Expectimax"
    agent_2 = "Expectimax"

    #prompt user for game mode
    answer = input("\n**** Welcome to Connect 4! ****" \
    "\nPlease choose a game mode:" \
    "\n   1) Human VS AI" \
    "\n   2) AI VS AI")

    #default game mode is AI vs Human
    if answer not in ["1", "2"]:
        print("INVALID INPUT. DEFAULTING TO AI VS HUMAN")
        answer = 1

    #if input is 1, then choose 1 AI with a set metric
    #if input is 2 then choose 2 AIs with a set metric
    if answer == "1":
        AI_VS_AI = False
        agent_1 = get_agent()
    else:
        agent_1 = get_agent()
        agent_2 = get_agent()

    #game board setup (visuals)
    pygame.init()
    SQAIZE = 100
    width = Cols * SQAIZE
    height = (Rows + 1) * SQAIZE
    size = (width, height)
    RADIUS = int(SQAIZE/2-3)
    screen = pygame.display.set_mode(size)
    pygame.display.update()

    #play the given game mode
    if AI_VS_AI:
        agent_vs_agent_game(screen, SQAIZE, RADIUS, agent_1[0], agent_1[1], agent_2[0], agent_2[1])
    else:
        game_driver(screen, SQAIZE, width, RADIUS, agent_1[0], "agent_1", agent_1[1])

#main to execute games
if __name__ == '__main__':
    main()
