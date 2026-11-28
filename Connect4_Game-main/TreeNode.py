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
# Takes in a board array and a level
# Returns list of all possible boards after next move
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
# Takes in a TreeNode
# Returns a TreeNode
def selection(parent_node):
    best_score = -100
    best_child = parent_node
    for child in parent_node.children:
        if child.visits == 0:
            return child
        else:
            score = child.score / child.visits + math.sqrt(
                CC * math.log(parent_node.visits) / child.visits)
            if score > best_score:
                best_score = score
                best_child = child
    return best_child

# Creates a child TreeNode from Poss_Child and adds it to children
# Takes in a TreeNode
# Returns a TreeNode
def expansion(parent_node):
    next_node = parent_node.Poss_Child.pop(random.randint(0, len(parent_node.Poss_Child)-1))
    child = TreeNode(next_node, parent_node, 1 ^ parent_node.turn, parent_node.level ^ 1)
    parent_node.children.append(child)
    return child

# Propagate results of simulation to all parent nodes.
def update(result, parent_node):
    while parent_node != None:
        # if result == parent_node.level:
        #     parent_node.score = parent_node + 1
        if result != 2:
            parent_node.score = (-1) ** (parent_node.level + result) + parent_node.score
        parent_node.visits = parent_node.visits + 1
        parent_node = parent_node.parent

# simulate random games
def simulation(board, level):

    # track results
    results = [0, 0, 0]

    # "volley" of 7 games
    for i in range(7):
        new_board = copy.deepcopy(board)
        for j in range(Cols*Rows):
            moves = GetNeighbourMoves(new_board, level)
            if not moves:
                break
            if j == 0 and i < len(moves):
                new_board = moves[i]
            else:
                new_board = random.choice(moves)
            if (Board.check_win_draw(new_board)!=2):
                break
            level = level ^ 1
        check = Board.check_win_draw(new_board)

        #it considers a draw as 2
        if(check == 3):
            check=2
        results[check] += 1

    # tied, return draw
    if results[0] == results[1]:
        return 2
    else:
        return results.index(max(results))