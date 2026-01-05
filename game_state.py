###THIS FILE IS THE GAMESTATE OF THE GAME ITSELF

from piece import Piece

class GameState: #current state of the game
    def __init__(self):
        #board
        self.rows = 8
        self.cols = 8

        #create board
        self.board = self.createInitialBoard()
        
        #turn
        self.whiteToMove = True #True is white False is black

        #moves
        self.moveLog = [] #log of moves

        #winner 
        self.winner = None #white, black, or none

        #kingPositions
        self.whiteKingPos = (7, 4)
        self.blackKingPos = (0, 4)

        #castling
        self.whiteCastleLeft = True
        self.whiteCastleRight = True
        self.blackCastleLeft = True
        self.blackCastleRight = True

        #enPassant
        self.enPassantTarget = None #(row, col)
    
    def createInitialBoard(self): #create starting board with all pieces
        board = [[None for _ in range(self.cols)] for _ in range(self.rows)]

        #black major pieces
        board[0][0] = Piece('rook',   'black', 0, 0)
        board[0][1] = Piece('knight', 'black', 0, 1)
        board[0][2] = Piece('bishop', 'black', 0, 2)
        board[0][3] = Piece('queen',  'black', 0, 3)
        board[0][4] = Piece('king',   'black', 0, 4)
        board[0][5] = Piece('bishop', 'black', 0, 5)
        board[0][6] = Piece('knight', 'black', 0, 6)
        board[0][7] = Piece('rook',   'black', 0, 7)

        #black pawns
        for col in range(self.cols):
            board[1][col] = Piece('pawn', 'black', 1, col)
        
        #white pawns
        for col in range(self.cols):
            board[6][col] = Piece('pawn', 'white', 6, col)
        
        #white major pieces
        board[7][0] = Piece('rook',   'white', 7, 0)
        board[7][1] = Piece('knight', 'white', 7, 1)
        board[7][2] = Piece('bishop', 'white', 7, 2)
        board[7][3] = Piece('queen',  'white', 7, 3)
        board[7][4] = Piece('king',   'white', 7, 4)
        board[7][5] = Piece('bishop', 'white', 7, 5)
        board[7][6] = Piece('knight', 'white', 7, 6)
        board[7][7] = Piece('rook',   'white', 7, 7)

        return board

    def getPiece(self, row, col):
        return self.board[row][col]

    def makeMove(self, move): #applies move to board, legality check is done in move_generation
        startRow, startCol = move.startRow, move.startCol
        endRow, endCol = move.endRow, move.endCol

        #states for castling and enPassant
        move.prevWhiteCastleLeft  = self.whiteCastleLeft
        move.prevWhiteCastleRight = self.whiteCastleRight
        move.prevBlackCastleLeft  = self.blackCastleLeft
        move.prevBlackCastleRight = self.blackCastleRight
        move.prevEnPassantTarget  = self.enPassantTarget

        pieceMoved = self.board[startRow][startCol]
        pieceCaptured = self.board[endRow][endCol]

        #Move piece
        self.board[endRow][endCol] = pieceMoved
        self.board[startRow][startCol] = None

        if pieceMoved is not None:
            pieceMoved.setPosition(endRow, endCol)

        move.pieceMoved = pieceMoved
        move.pieceCaptured = pieceCaptured

        #check king
        if pieceMoved is not None and pieceMoved.kind == 'king':
            if self.whiteToMove:
                self.whiteKingPos = (endRow, endCol)
            else:
                self.blackKingPos = (endRow, endCol)
        
        #special moves
        #promotion
        if pieceMoved.kind == 'pawn' and (endRow == 0 or endRow == 7):
            move.isPromotion = True
            #chosen from ui
            pieceMoved.kind = move.promotionChoice
        
        #castling
        if pieceMoved.kind == 'king' and abs(endCol - startCol) == 2: #king moves 2 squares instead of 1
            move.isCastle = True
            
            if pieceMoved.color == 'white': #white king moved
                row = 7
                if endCol > startCol: #moved right
                    move.castleRookStart = (row, 7)
                    move.castleRookEnd = (row, 5)

                    #move rook
                    self.board[row][5] = self.board[row][7]
                    self.board[row][7] = None

                else:
                    move.castleRookStart = (row, 0)
                    move.castleRookEnd = (row, 3)

                    #move rook
                    self.board[row][3] = self.board[row][0]
                    self.board[row][0] = None
            else:
                row = 0
                if endCol > startCol: #moved right
                    move.castleRookStart = (row, 7)
                    move.castleRookEnd = (row, 5)

                    #move rook
                    self.board[row][5] = self.board[row][7]
                    self.board[row][7] = None
                else:
                    move.castleRookStart = (row, 0)
                    move.castleRookEnd = (row, 3)

                    #move rook
                    self.board[row][3] = self.board[row][0]
                    self.board[row][0] = None
        
        #enPassant
        if (pieceMoved.kind == 'pawn' 
            and self.enPassantTarget != None
            and (endRow, endCol) == self.enPassantTarget):
            move.isEnPassant = True

            if pieceMoved.color == 'white':
                capturedRow = endRow + 1
            else:
                capturedRow = endRow - 1
            capturedCol = endCol

            move.enPassantCapturedPos = (capturedRow, capturedCol)
            move.pieceCaptured = self.board[capturedRow][capturedCol]
            
            #remove pawn
            self.board[capturedRow][capturedCol] = None
        
        #castling Rights
        if pieceMoved.kind == 'king':
            if pieceMoved.color == 'white':
                self.whiteCastleLeft = False
                self.whiteCastleRight = False
            else:
                self.blackCastleLeft = False
                self.blackCastleRight = False

        #if rook moved
        if pieceMoved.kind == 'rook':
            if startRow == 7: #white rook moved
                if startCol == 0:
                    self.whiteCastleLeft = False
                else:
                    self.whiteCastleRight = False
            elif startRow == 0:
                if startCol == 0:
                    self.blackCastleLeft = False
                else:
                    self.blackCastleRight = False
        
        #enPassant target
        if pieceMoved.kind == 'pawn' and abs(endRow - startRow) == 2:
            self.enPassantTarget = ((startRow + endRow) // 2, startCol)
        else:
            self.enPassantTarget = None


        #add move to log
        self.moveLog.append(move)

        #switch player
        self.whiteToMove = not self.whiteToMove
    
    def undoMove(self): #undo last move played
        if len(self.moveLog) == 0:
            return

        lastMove = self.moveLog.pop()

        startRow, startCol = lastMove.startRow, lastMove.startCol
        endRow, endCol = lastMove.endRow, lastMove.endCol

        #enPassant move
        if lastMove.isEnPassant:
            self.board[startRow][startCol] = lastMove.pieceMoved #pawn goes back
            self.board[endRow][endCol] = None
            lastMove.pieceMoved.setPosition(startRow, startCol)

            #restore captured pawn
            capRow, capCol = lastMove.enPassantCapturedPos
            self.board[capRow][capCol] = lastMove.pieceCaptured
        else:
            #restore the move
            self.board[startRow][startCol] = lastMove.pieceMoved
            self.board[endRow][endCol] = lastMove.pieceCaptured
            lastMove.pieceMoved.setPosition(startRow, startCol)
        
        #if Promotion
        if lastMove.isPromotion:
            lastMove.pieceMoved.kind = 'pawn'
        
        #if castle
        if lastMove.isCastle:
            rStartRow, rStartCol = lastMove.castleRookStart
            rEndRow, rEndCol = lastMove.castleRookEnd

            self.board[rStartRow][rStartCol] = self.board[rEndRow][rEndCol]
            self.board[rEndRow][rEndCol] = None

        #check king
        if lastMove.pieceMoved is not None and lastMove.pieceMoved.kind == 'king':
            if lastMove.pieceMoved.color == 'white':
                self.whiteKingPos = (startRow, startCol)
            else:
                self.blackKingPos = (startRow, startCol)

        #undo states
        self.whiteCastleLeft  = lastMove.prevWhiteCastleLeft
        self.whiteCastleRight = lastMove.prevWhiteCastleRight
        self.blackCastleLeft  = lastMove.prevBlackCastleLeft
        self.blackCastleRight = lastMove.prevBlackCastleRight
        self.enPassantTarget  = lastMove.prevEnPassantTarget

        #switch player
        self.whiteToMove = not self.whiteToMove
        


    


class Move:
    def __init__(self, startRow, startCol, endRow, endCol):
        self.startRow = startRow
        self.startCol = startCol
        self.endRow = endRow
        self.endCol = endCol

        self.pieceMoved = None #Gamestate.makemove will define it 
        self.pieceCaptured = None

        #flags
        self.isPromotion = False
        self.promotionChoice = None #queen, rook, etc.
        self.isCastle = False
        self.castleRookStart = None #(row, col) of original rook location (might need function?)
        self.castleRookEnd = None  #(row, col) of where the rook will end up going to
        self.isEnPassant = False 
        self.enPassantCapturedPos = None #(row, col)

        #checks so undoMove and restore
        self.prevWhiteCastleLeft = None
        self.prevWhiteCastleRight = None
        self.prevBlackCastleLeft = None
        self.prevBlackCastleRight = None
        self.prevEnPassantTarget = None
    
    def __repr__(self):
        return f"Move(({self.startRow}, {self.startCol}) --> ({self.endRow}, {self.endCol}))"