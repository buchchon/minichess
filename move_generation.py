###THIS FILE CALCULATES AND SHOWS ALL THE LEGAL POSSIBLE MOVES WITHIN A CURRENT GAMESTATE

from game_state import GameState, Move

def generateLegalMoves(gs): #generates all legal moves in current gameState where king wont be checked
    pseudoMoves = generatePseudoLegalMoves(gs)
    legalMoves = []

    for move in pseudoMoves:
        #make the move
        gs.makeMove(move)

        #change sides
        movingWhite = not gs.whiteToMove

        #if side that just moved isn't checked, move must be legal
        if not inCheck(gs, movingWhite):
            legalMoves.append(move)
        
        gs.undoMove()
    return legalMoves

def generatePseudoLegalMoves(gs): #dont check if king is checked, use for generateLegalMoves
    moves = []
    board = gs.board

    for r in range(gs.rows):
        for c in range(gs.cols):
            piece = board[r][c]
            if piece is None: #no piece on this specific row
                continue

            if (gs.whiteToMove and piece.color != 'white') or (not gs.whiteToMove and piece.color != 'black'):
                continue #check if dif color piece

            if piece.kind == 'pawn':
                addPawnMoves(gs, r, c, moves)
            elif piece.kind == 'knight':
                addKnightMoves(gs, r, c, moves)
            elif piece.kind == 'bishop':
                addBishopMoves(gs, r, c, moves)
            elif piece.kind == 'rook':
                addRookMoves(gs, r, c, moves)
            elif piece.kind == 'queen':
                addQueenMoves(gs, r, c, moves)
            elif piece.kind == 'king':
                addKingMoves(gs, r, c, moves)
    
    return moves



def inCheck(gs, whiteToMove): #return True if given king's side in check
    #white to move = True means white king is attacked

    if whiteToMove:
        kr, kc = gs.whiteKingPos
        return squareAttacked(gs, kr, kc, byWhite=False)
    else:
        kr, kc = gs.blackKingPos
        return squareAttacked(gs, kr, kc, byWhite=True)
    

def inCheckmate(gs, whiteToMove):
    #return true if in check and no legal moves

    if not inCheck(gs, whiteToMove):
        return False

    currentTurn = gs.whiteToMove
    gs.whiteToMove = whiteToMove
    moves = generateLegalMoves(gs)
    gs.whiteToMove = currentTurn

    return len(moves) == 0 #no legal moves that can protect king

def inStalemate(gs, whiteToMove):
    #return true if not in check but no legal moves

    if inCheck(gs, whiteToMove):
        return False

    currentTurn = gs.whiteToMove
    gs.whiteToMove = whiteToMove
    moves = generateLegalMoves(gs)
    gs.whiteToMove = currentTurn

    return len(moves) == 0

def isDraw(gs):
    return inStalemate(gs, gs.whiteToMove)

#Piece specific move generators
def addPawnMoves(gs, r, c, moves):
    board = gs.board
    piece = board[r][c]
    if piece is None:
        return 
    
    #White pawns move up, black pawns move down
    direction = -1 if piece.color == 'white' else 1
    startRow = 6 if piece.color == 'white' else 1

    #one square forward
    oneStepRow = r + direction
    if 0 <= oneStepRow < gs.rows and board[oneStepRow][c] is None:
        moves.append(Move(r, c, oneStepRow, c))

        #two square forward
        twoStepRow = r + 2 * direction
        if r == startRow and 0 <= twoStepRow < gs.rows and board[oneStepRow][c] is None and board[twoStepRow][c] is None:
            moves.append(Move(r, c, twoStepRow, c))
    
    #diagonal capture and en passant
    for dc in (-1, 1):
        capRow = r + direction
        capCol = c + dc
        if 0 <= capRow < gs.rows and 0 <= capCol < gs.cols:
            targetPiece = board[capRow][capCol]

            #normal capture
            if targetPiece is not None and targetPiece.color != piece.color:
                moves.append(Move(r, c, capRow, capCol))
            
            #en passant
            if gs.enPassantTarget is not None and (capRow, capCol) == gs.enPassantTarget:
                moves.append(Move(r, c, capRow, capCol))

def addKnightMoves(gs, r, c, moves):
    board = gs.board
    piece = board[r][c]
    if piece is None:
        return
    
    knightOffsets = [
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1),
    ]

    for dr, dc in knightOffsets:
        nr, nc = r + dr, c + dc
        if 0 <= nr < gs.rows and 0 <= nc < gs.cols:
            targetPiece = board[nr][nc]
            if targetPiece is None or targetPiece.color != piece.color:
                moves.append(Move(r, c, nr, nc))

def addSlidingMoves(gs, r, c, moves, directions): #helper for bishop rooks, queens, slide till blocked
    board = gs.board
    piece = board[r][c]
    if piece is None:
        return

    for dr, dc in directions:
        nr, nc = r + dr, c + dc
        while 0 <= nr < gs.rows and 0 <= nc < gs.cols:
            targetPiece = board[nr][nc]
            if targetPiece is None:
                moves.append(Move(r, c, nr, nc))
            else:
                if targetPiece.color != piece.color:
                    moves.append(Move(r, c, nr, nc))
                break
            nr += dr
            nc += dc

def addBishopMoves(gs, r, c, moves):
    bishopDirections = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    addSlidingMoves(gs, r, c, moves, bishopDirections)

def addRookMoves(gs, r, c, moves):
    rookDirections = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    addSlidingMoves(gs, r, c, moves, rookDirections)

def addQueenMoves(gs, r, c, moves):
    queenDirections = [
        (-1, -1), (-1, 1), (1, -1), (1, 1),
        (-1, 0), (1, 0), (0, -1), (0, 1),
    ]
    addSlidingMoves(gs, r, c, moves, queenDirections)

def addKingMoves(gs, r, c, moves): #ADAPTED FROM CSA ISKINGSTOUR
    board = gs.board
    piece = board[r][c]
    if piece is None:
        return

    #normal king moves
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < gs.rows and 0 <= nc < gs.cols:
                targetPiece = board[nr][nc]
                if targetPiece is None or targetPiece.color != piece.color:
                    moves.append(Move(r, c, nr, nc))
    
    #castling
    if piece.color == 'white' and (r, c) == (7, 4):
        #kingside
        if gs.whiteCastleRight:
            if board[7][5] is None and board[7][6] is None:
                if (not squareAttacked(gs, 7, 4, byWhite=False) and
                    not squareAttacked(gs, 7, 5, byWhite=False) and
                    not squareAttacked(gs, 7, 6, byWhite=False)):
                    moves.append(Move(7, 4, 7, 6))
        
        #queenside
        if gs.whiteCastleLeft:
            if board[7][1] is None and board[7][2] is None and board[7][3] is None:
                if (not squareAttacked(gs, 7, 4, byWhite=False) and 
                    not squareAttacked(gs, 7, 3, byWhite=False) and 
                    not squareAttacked(gs, 7, 2, byWhite=False)):
                    moves.append(Move(7, 4, 7, 2))
    
    elif piece.color == 'black' and (r, c) == (0, 4):
        #kingside
        if gs.blackCastleRight:
            if board[0][5] is None and board[0][6] is None:
                if (not squareAttacked(gs, 0, 4, byWhite=True) and 
                    not squareAttacked(gs, 0, 5, byWhite=True) and 
                    not squareAttacked(gs, 0, 6, byWhite=True)):
                    moves.append(Move(0, 4, 0, 6))
        
        #queenside
        if gs.blackCastleLeft:
            if board[0][1] is None and board[0][2] is None and board[0][3] is None:
                if (not squareAttacked(gs, 0, 4, byWhite=True) and 
                   not squareAttacked(gs, 0, 3, byWhite=True) and 
                   not squareAttacked(gs, 0, 2, byWhite=True)):
                    moves.append(Move(0, 4, 0, 2))


#attack detection
def squareAttacked(gs, row, col, byWhite):
    #return Tue if square is attakced by givenside, byWhite=True if attacked from white pieces
    board = gs.board
    attackerColor = 'white' if byWhite else 'black'

    #PAWN
    if byWhite:
        #white pawns attack diagonally up
        pawnRow = row + 1
        for dc in (-1, 1):
            pawnCol = col + dc
            if 0 <= pawnRow < gs.rows and 0 <= pawnCol < gs.cols:
                piece = board[pawnRow][pawnCol]
                if piece is not None and piece.color == attackerColor and piece.kind == 'pawn':
                    return True
    else:
        #black pawns attack down
        pawnRow = row - 1
        for dc in (-1, 1):
            pawnCol = col + dc
            if 0 <= pawnRow < gs.rows and 0 <= pawnCol < gs.cols:
                piece = board[pawnRow][pawnCol]
                if piece is not None and piece.color == attackerColor and piece.kind == 'pawn':
                    return True
                
    #KNIGHT
    knightOffsets = [
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1),
    ]
    for dr, dc in knightOffsets:
        nr, nc = row + dr, col + dc
        if 0 <= nr < gs.rows and 0 <= nc < gs.cols:
            piece = board[nr][nc]
            if piece is not None and piece.color == attackerColor and piece.kind == 'knight':
                return True
    
    #BISHOP QUEEN DIAGONAL
    diagDirections = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    for dr, dc in diagDirections:
        nr, nc = row + dr, col + dc
        while 0 <= nr < gs.rows and 0 <= nc < gs.cols:
            piece = board[nr][nc]
            if piece is not None:
                if piece.color == attackerColor and (piece.kind == 'bishop' or piece.kind == 'queen'):
                    return True
                break
            nr += dr
            nc += dc
    
    #ROOK QUEEN ORTHOGONAL
    orthoDirections = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in orthoDirections:
        nr, nc = row + dr, col + dc
        while 0 <= nr < gs.rows and 0 <= nc < gs.cols:
            piece = board[nr][nc]
            if piece is not None:
                if piece.color == attackerColor and (piece.kind == 'rook' or piece.kind == 'queen'):
                    return True
                break
            nr += dr
            nc += dc
    
    #KING ATTACKS
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if 0 <= nr < gs.rows and 0 <= nc < gs.cols:
                piece = board[nr][nc]
                if piece is not None and piece.color == attackerColor and piece.kind == 'king':
                    return True
    
    return False