"""
This is the TREENODE file modeled from the original baseline code from: https://github.com/captnofdead/Connect4_Game.
It contains the TreeNode class and the GetNeighbourMoves function to create a tree structure for the game state.

Each node contains the current state of the board, the score, the number of visits, the parent node, 
the list of child nodes, and the turn of the player.

"""

#copy for deep copying the board state
import copy

#Number of rows and columns in the board
Cols = 7
Rows = 6

# This class represents a node in the game tree.
class TreeNode:

    #constructor for the TreeNode class
    def __init__(self, state, parent, turn):
        self.state = state
        self.score = 0
        self.visits = 0
        self.parent = parent
        self.children = []
        self.turn = turn
        self.Poss_Child = GetNeighbourMoves(state, turn)
        
# function that returns children possible for a parent node (e.i. the next possible moves for a given board state and turn)
def GetNeighbourMoves(parent_node, turn):

    # create a list of child nodes for the given parent node and turn
    child_nodes = []
    
    # loop through each column of the board and check if the top row is empty (2)
    for i in range(Cols):
        board_cpy = copy.deepcopy(parent_node)
        if board_cpy[0][i] == 2:
            for j in range(Rows):
                if board_cpy[Rows - j - 1][i] == 2:
                    board_cpy[Rows - j - 1][i] = turn
                    # append the new board state to the list of child nodes and break the loop
                    child_nodes.append(board_cpy)
                    break
    # return the list of child nodes
    return child_nodes
