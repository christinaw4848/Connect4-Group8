import numpy as np
import random
import math
import copy
Rows = 6 #was 5
Cols = 7 #was 6

# changed params from 5, 6 to 6, 7
# fixed col and row issue
def create_board(n = Rows, m = Cols):
    Rows = n
    Cols = m
    return [[2 for c in range(Cols)] for r in range(Rows)]



def final_move(board, move):
    for r in range(Rows):
        for c in range(Cols-3):
            if board[r][c] == move and board[r][c+1] == move and board[r][c+2] == move and board[r][c+3] == move:
                return True

    for r in range(Rows-3):
        for c in range(Cols):
            if board[r][c] == move and board[r+1][c] == move and board[r+2][c] == move and board[r+3][c] == move:
                return True

    for r in range(Rows-3):
        for c in range(Cols-3):
            if board[r][c] == move and board[r+1][c+1] == move and board[r+2][c+2] == move and board[r+3][c+3] == move:
                return True

    for r in range(3, Rows):
        for c in range(Cols-3):
            if board[r][c] == move and board[r-1][c+1] == move and board[r-2][c+2] == move and board[r-3][c+3] == move:
                return True

    count = 0

    for c in range(Cols):
        if board[0][c] != 0:
            count = count + 1
    if count == Cols:
        return 3

    return False


"""def get_turn(turn):
    return 2 if turn == 1 else 1


def valid_move(board, turn):
    if board[0][turn] == 0:
        return True
    return False


def valid_moves(board):
    moves = []
    for c in range(Cols):
        if board[0][c] == 0:
            moves.append(c)
    return moves


def get_next_open_row(board, col):
    for r in range(Rows):
        if board[r][col] == 0:
            return r"""


def print_board(board):
    print(board)
    
