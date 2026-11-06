import random
import math
import copy
import Board
Cols = 7
Rows = 6
CC = 2

class TreeNode:
    def __init__(self, state, parent, turn, level):
        self.state = state
        self.score = 0
        self.visits = 0
        self.parent = parent
        self.children = []
        self.turn = turn
        self.Poss_Child = GetNeighbourMoves(state, level)
        self.level = level

# This is a very important function and it returns the
# possible children possible for a parent node i.e. if a board has state A
# what are the next state possible
def GetNeighbourMoves(parent_node, level):
    child_nodes = []
    for i in range(Cols):
        board_cpy = copy.deepcopy(parent_node)
        if board_cpy[0][i] == 2:
            for j in range(Rows):
                if board_cpy[Rows - j - 1][i] == 2:
                    board_cpy[Rows - j - 1][i] = level ^ 1
                    child_nodes.append(board_cpy)
                    break
    return child_nodes

# Function for selection in MCTS
# it selects the child which has the best uct score and returns it
# or selects the child which has not been visited even once
def selection(parent_node):
    n = len(parent_node.children)
    best_score = -100
    best_child = parent_node
    for i in range(n):
        if parent_node.children[i].visits == 0:
            return parent_node.children[i]
        else:
            score = parent_node.children[i].score / parent_node.children[i].visits + math.sqrt(
                CC * math.log(parent_node.visits) / parent_node.children[i].visits)
            if score > best_score:
                best_score = score
                best_child = parent_node.children[i]
    return best_child

def expansion(parent_node):
    next_node = random.choice(parent_node.Poss_Child)
    nodes = parent_node.Poss_Child
    index = nodes.index(next_node)
    nodes.pop(index)
    parent_node.Poss_Child = nodes
    # for i in range(len(parent_node.Poss_Child)):
    #     if parent_node.Poss_Child[i] != next_node:
    #         nodes.append(parent_node.Poss_Child[i])
    # parent_node.Poss_Child = nodes
    child = TreeNode(next_node, parent_node, 1 ^ parent_node.turn, parent_node.level ^ 1)
    parent_node.children.append(child)
    return child

def update(result, parent_node):
    while parent_node != None:
        # if result == parent_node.level:
        #     parent_node.score = parent_node + 1
        if result != 2:
            parent_node.score = (-1) ** (parent_node.level + result) + parent_node.score
        parent_node.visits = parent_node.visits + 1
        parent_node = parent_node.parent

def simulation(board, level):
    # printstate(board)
    # i = 1
    while True:
        # printstate(board)
        moves = GetNeighbourMoves(board, level)
        # if i == 5:
        #     printstate(moves[0])
        #     printstate(moves[1])
        #     printstate(moves[2])
        #     printstate(moves[3])
        #     printstate(moves[4])
        # i += 1
        if not moves:
            return Board.checkwin(board)
        board = random.choice(moves)
        if (Board.checkwin(board) == 2 and Board.checkdraw(board)) or Board.checkwin(board) == 1 or Board.checkwin(board) == 0:
            break
        level = level ^ 1
    return Board.checkwin(board)