###THIS FILE IS ALL THE CODE FOR THE COMPUTER FOR BOARD EVALUATION AND SUCH

from math import inf
from move_generation import generateLegalMoves, inCheckmate, inStalemate, isDraw
from game_state import GameState

###EVALUATION

#PIECE TABLE THIS IS FROM A WEBSITE

PAWN_TABLE = [
    [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    [5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0],
    [1.0, 1.0, 2.0, 3.0, 3.0, 2.0, 1.0, 1.0],
    [0.5, 0.5, 1.0, 2.5, 2.5, 1.0, 0.5, 0.5],
    [0.0, 0.0, 0.5, 2.0, 2.0, 0.5, 0.0, 0.0],
    [0.5,-0.5, 0.0, 1.5, 1.5, 0.0,-0.5, 0.5],
    [0.5, 1.0, 1.0,-2.0,-2.0, 1.0, 1.0, 0.5],
    [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
]

KNIGHT_TABLE = [
    [-5.0,-4.0,-3.0,-3.0,-3.0,-3.0,-4.0,-5.0],
    [-4.0,-2.0, 0.0, 0.0, 0.0, 0.0,-2.0,-4.0],
    [-3.0, 0.0, 1.0, 1.5, 1.5, 1.0, 0.0,-3.0],
    [-3.0, 0.5, 1.5, 2.0, 2.0, 1.5, 0.5,-3.0],
    [-3.0, 0.0, 1.5, 2.0, 2.0, 1.5, 0.0,-3.0],
    [-3.0, 0.5, 1.0, 1.5, 1.5, 1.0, 0.5,-3.0],
    [-4.0,-2.0, 0.0, 0.5, 0.5, 0.0,-2.0,-4.0],
    [-5.0,-4.0,-3.0,-3.0,-3.0,-3.0,-4.0,-5.0],
]

BISHOP_TABLE = [
    [-2.0,-1.0,-1.0,-1.0,-1.0,-1.0,-1.0,-2.0],
    [-1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-1.0],
    [-1.0, 0.0, 0.5, 1.0, 1.0, 0.5, 0.0,-1.0],
    [-1.0, 0.5, 0.5, 1.0, 1.0, 0.5, 0.5,-1.0],
    [-1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0,-1.0],
    [-1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,-1.0],
    [-1.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.5,-1.0],
    [-2.0,-1.0,-1.0,-1.0,-1.0,-1.0,-1.0,-2.0],
]

ROOK_TABLE = [
    [ 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    [ 0.5, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.5],
    [-0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-0.5],
    [-0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-0.5],
    [-0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-0.5],
    [-0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-0.5],
    [-0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-0.5],
    [ 0.0, 0.0, 0.0, 0.5, 0.5, 0.0, 0.0, 0.0],
]

QUEEN_TABLE = [
    [-2.0,-1.0,-1.0,-0.5,-0.5,-1.0,-1.0,-2.0],
    [-1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,-1.0],
    [-1.0, 0.0, 0.5, 0.5, 0.5, 0.5, 0.0,-1.0],
    [-0.5, 0.0, 0.5, 0.5, 0.5, 0.5, 0.0,-0.5],
    [ 0.0, 0.0, 0.5, 0.5, 0.5, 0.5, 0.0,-0.5],
    [-1.0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.0,-1.0],
    [-1.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0,-1.0],
    [-2.0,-1.0,-1.0,-0.5,-0.5,-1.0,-1.0,-2.0],
]

# King piece-square table (middlegame style)
KING_TABLE = [
    [-3.0,-4.0,-4.0,-5.0,-5.0,-4.0,-4.0,-3.0],
    [-3.0,-4.0,-4.0,-5.0,-5.0,-4.0,-4.0,-3.0],
    [-3.0,-4.0,-4.0,-5.0,-5.0,-4.0,-4.0,-3.0],
    [-3.0,-4.0,-4.0,-5.0,-5.0,-4.0,-4.0,-3.0],
    [-2.0,-3.0,-3.0,-4.0,-4.0,-3.0,-3.0,-2.0],
    [-1.0,-2.0,-2.0,-2.0,-2.0,-2.0,-2.0,-1.0],
    [ 2.0, 2.0, 0.0, 0.0, 0.0, 0.0, 2.0, 2.0],
    [ 2.0, 3.0, 1.0, 0.0, 0.0, 1.0, 3.0, 2.0],
]

PIECE_SQUARE_TABLES = {
    'pawn':   PAWN_TABLE,
    'knight': KNIGHT_TABLE,
    'bishop': BISHOP_TABLE,
    'rook':   ROOK_TABLE,
    'queen':  QUEEN_TABLE,
    'king':   KING_TABLE,
}


def getPieceSquareScore(piece, row, col):
    #return position bonus

    table = PIECE_SQUARE_TABLES.get(piece.kind)

    if table is None:
        return 0.0
    
    if piece.color == 'white':
        return table[row][col]
    else:
        #flip for black
        return table[7-row][col]

def evaluateBoard(gs, aiColor): #returns a numeric score from pov, positive = good, negative = bad
    if inCheckmate(gs, gs.whiteToMove):
        sideToMove = 'white' if gs.whiteToMove else 'black'
        if sideToMove == aiColor:
            return -100000
        else:
            #opponent is checkmate
            return 100000
    
    if inStalemate(gs, gs.whiteToMove) or isDraw(gs):
        return 0
    
    score = 0.0
    for r in range(gs.rows):
        for c in range(gs.cols):
            piece = gs.board[r][c]
            if piece is None:
                continue
            
            material = piece.value
            positional = getPieceSquareScore(piece, r, c)

            pieceTotal = material + positional

            if piece.color == aiColor:
                score += pieceTotal
            else:
                score -= pieceTotal

    return score

###MINIMAX
def isAiToMove(gs, aiColor):
    return (gs.whiteToMove and aiColor == 'white') or (not gs.whiteToMove and aiColor == 'black')

def applyPromotionIfNeeded(gs, move):
    #for the sake of simplicity, we will have ai auto promote to queen
    
    startRow, startCol = move.startRow, move.startCol
    endRow, endCol = move.endRow, move.endCol
    piece = gs.board[startRow][startCol]

    if piece is None:
        return

    if piece.kind == 'pawn' and (endRow == 0 or endRow == gs.rows - 1):
        if move.promotionChoice is None:
            move.promotionChoice = 'queen'

def minimax(gs, depth, alpha, beta, aiColor):
    #base case
    if depth == 0 or inCheckmate(gs, gs.whiteToMove) or isDraw(gs):
        return evaluateBoard(gs, aiColor), None
    
    moves = generateLegalMoves(gs)

    if len(moves) == 0:
        #no leagl moves
        return evaluateBoard(gs, aiColor), None

    bestMove = None

    if isAiToMove(gs, aiColor):
        #maximize for ai
        maxEval = -inf
        for move in moves:
            applyPromotionIfNeeded(gs, move)
            gs.makeMove(move)
            evalScore, _ = minimax(gs, depth - 1, alpha, beta, aiColor)
            gs.undoMove()

            if evalScore > maxEval:
                maxEval = evalScore
                bestMove = move
            
            if evalScore > alpha:
                alpha = evalScore
            if beta <= alpha:
                break
    
        return maxEval, bestMove
    
    else:
        #minimize oppponent
        minEval = inf
        for move in moves:
            applyPromotionIfNeeded(gs, move)
            gs.makeMove(move)
            evalScore, _ = minimax(gs, depth - 1, alpha, beta, aiColor)
            gs.undoMove()

            if evalScore < minEval:
                minEval = evalScore
                bestMove = move

            if evalScore < beta:
                beta = evalScore
            if beta <= alpha:
                break

        return minEval, bestMove


def findBestMove(gs, depth=2, aiColor='black'):
    #ui will call
    _, bestMove = minimax(gs, depth, -inf, inf, aiColor)
    return bestMove