import copy

Cols = 7
Rows = 6

class TreeNode:
    def __init__(self, state, parent, turn):
        self.state = state
        self.score = 0
        self.visits = 0
        self.parent = parent
        self.children = []
        self.turn = turn
        self.Poss_Child = GetNeighbourMoves(state, turn)
        
# This is a very important function and it returns the
# possible children possible for a parent node i.e. if a board has state A
# what are the next state possible
# Takes in a board array and a turn
# Returns list of all possible boards after next move
def GetNeighbourMoves(parent_node, turn):
    child_nodes = []
    for i in range(Cols):
        board_cpy = copy.deepcopy(parent_node)
        if board_cpy[0][i] == 2:
            for j in range(Rows):
                if board_cpy[Rows - j - 1][i] == 2:
                    board_cpy[Rows - j - 1][i] = turn
                    child_nodes.append(board_cpy)
                    break
    return child_nodes
