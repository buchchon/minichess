###RUN THE CODE ON THIS FILE (this is basically main.py)
###This file handles all the user interface

### A LOT IS ADAPTED FROM TETRIS

from cmu_graphics import *
from game_state import GameState, Move
from move_generation import generateLegalMoves, inCheckmate, inStalemate, inCheck 
from ai import findBestMove


###CMU GRAPHICS
def onAppStart(app):
    app.rows = 8
    app.cols = 8
    app.height = 1000
    app.width = 1000

    app.boardLeft = 100
    app.boardTop = 150
    app.boardWidth = 800
    app.boardHeight = 800
    app.cellBorderWidth = 3

    #game state
    app.gs = GameState()
    app.validMoves = generateLegalMoves(app.gs)
    app.selectedSquare = None #(row, col)
    app.gameOver = False
    app.statusMessage = 'White to Move'

    #ai
    app.modeIndex = 0 #0 = pvp, 1, 2, 3, = difficulty
    app.vsComputer = False
    app.stepsPerSecond = 8  #MAY CHANGE
    app.aiPending = False
    app.aiDelaySteps = 0
    app.aiDepthForMove = 0
    
    #toggle button
    app.modeButtonWidth = 260
    app.modeButtonHeight = 40
    app.modeButtonRight = app.width - 20
    app.modeButtonTop = 20

    app.promotionPending = False      
    app.promotionMove = None          
    
    app.positionCounts = {} 
    recordPosition(app)

    setupPromotionButtons(app) 

    updateGameStatus(app)



def redrawAll(app): 
    drawBoard(app)
    drawBoardBorder(app)
    drawPieces(app)
    drawSelection(app)
    drawPromotionUI(app)

    drawHeader(app)

def onStep(app):
    if app.aiPending:
        if app.aiDelaySteps > 0:
            app.aiDelaySteps -= 1
        else:
            # time to actually make the AI move
            app.aiPending = False
            aiMove = findBestMove(app.gs, depth=app.aiDepthForMove, aiColor='black')
            if aiMove is not None:
                app.gs.makeMove(aiMove)
                app.validMoves = generateLegalMoves(app.gs)
                app.selectedSquare = None
                recordPosition(app)
                updateGameStatus(app)

###Events
def onMousePress(app, mouseX, mouseY):
    
    if app.promotionPending:
        handlePromotionClick(app, mouseX, mouseY)
        return
    
    #top right button
    if pointInModeButton(app, mouseX, mouseY):
        toggleMode(app)
        return

    #game over
    if app.gameOver and pointInBoard(app, mouseX, mouseY):
        resetGame(app)
        return

    #Normal board click
    if not pointInBoard(app, mouseX, mouseY):
        return
    
    row, col = getCell(app, mouseX, mouseY)
    if row is None:
        return

    handleBoardClick(app, row, col)

### GAME LOGIC

def getPositionKey(gs):
    chars = []
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece is None:
                chars.append('.')
            else:
                #'wp' for white pawn, 'bk' for black king
                chars.append(piece.color[0] + piece.kind[0])
    side = 'w' if gs.whiteToMove else 'b'
    return ''.join(chars) + ' ' + side


def recordPosition(app):
    key = getPositionKey(app.gs)
    app.positionCounts[key] = app.positionCounts.get(key, 0) + 1

def setupPromotionButtons(app): #Create buttons 
    app.promotionButtons = []  

    x1 = app.boardLeft + app.boardWidth + 10  
    w = 80
    h = 40
    labels = [('Q', 'queen'), ('R', 'rook'),
              ('B', 'bishop'), ('N', 'knight')]

    for i, (label, kind) in enumerate(labels):
        y1 = app.boardTop + i * (h + 10)
        button = {
            'x1': x1,
            'y1': y1,
            'w': w,
            'h': h,
            'label': label,
            'kind': kind,   
        }
        app.promotionButtons.append(button)

def handlePromotionClick(app, x, y):
    for button in app.promotionButtons:
        x1, y1, w, h = button['x1'], button['y1'], button['w'], button['h']
        if x1 <= x <= x1 + w and y1 <= y <= y1 + h:
            # player chose this piece type
            choice = button['kind'] 
            move = app.promotionMove
            move.promotionChoice = choice 

            app.gs.makeMove(move)
            app.validMoves = generateLegalMoves(app.gs)

            # clear promotion state
            app.promotionPending = False
            app.promotionMove = None

            updateGameStatus(app)

            #computer responds
            if app.vsComputer and not app.gameOver:
                depth = getAiDepth(app)
                if depth > 0:
                    app.aiPending = True
                    app.aiDepthForMove = depth
                    app.aiDelaySteps = int(1 * app.stepsPerSecond)


            return

def getAiDepth(app): #return search depth
    if app.modeIndex == 1:
        return 1   # Easy
    elif app.modeIndex == 2:
        return 2   # Medium
    elif app.modeIndex == 3:
        return 3   # Hard
    return 0


def handleBoardClick(app, row, col):
    piece = app.gs.getPiece(row, col)
    sideToMove = 'white' if app.gs.whiteToMove else 'black'

    #Nothing selected
    if app.selectedSquare == None:
        if piece is not None and piece.color == sideToMove:
            app.selectedSquare = (row, col)
        return

    selRow, selCol = app.selectedSquare

    #deselect
    if row == selRow and col == selCol:
        app.selectedSquare = None
        return
    
    #makemove
    candidate = Move(selRow, selCol, row, col)
    chosenMove = None

    for move in app.validMoves:
        if (move.startRow == candidate.startRow and
            move.startCol == candidate.startCol and
            move.endRow == candidate.endRow and
            move.endCol == candidate.endCol):
            chosenMove = move
            break
    
    if chosenMove is not None:
        if getattr(chosenMove, 'isPromotion', False):
            app.promotionPending = True
            app.promotionMove = chosenMove
            app.statusMessage = 'Promotion! Choose a piece on the right.'
            app.selectedSquare = None
            return
        
        #make the move
        app.gs.makeMove(chosenMove)
        app.validMoves = generateLegalMoves(app.gs)
        app.selectedSquare = None
        recordPosition(app)
        updateGameStatus(app)

        #computer responds
        if app.vsComputer and not app.gameOver:
            depth = getAiDepth(app)
            if depth > 0:
                app.aiPending = True
                app.aiDepthForMove = depth
                app.aiDelaySteps = int(1 * app.stepsPerSecond)
    else:
        if piece is not None and piece.color == sideToMove:
            app.selectedSquare = (row, col)
        else:
            app.selectedSquare = None


def updateGameStatus(app):
    whiteToMove = app.gs.whiteToMove

    if inCheckmate(app.gs, whiteToMove):
        app.gameOver = True
        winner = 'Black' if whiteToMove else 'White'
        app.statusMessage = f'Checkmate! {winner} wins.'
    elif inStalemate(app.gs, whiteToMove):
        app.gameOver = True
        app.statusMessage = 'Stalemate.'
    else:
        key = getPositionKey(app.gs)
        if app.positionCounts.get(key, 0) >= 3:
            app.gameOver = True
            app.statusMessage = 'Draw by repetition.'
            return
        
        app.gameOver = False
        side = 'White' if whiteToMove else 'Black'
        if inCheck(app.gs, whiteToMove):
            app.statusMessage = f'{side} to move — Check!'
        else:
            app.statusMessage = f'{side} to move'


def resetGame(app):
    app.gs = GameState()
    app.validMoves = generateLegalMoves(app.gs)
    app.selectedSquare = None
    app.gameOver = False
    app.promotionPending = False
    app.promotionMove = None
    app.positionCounts = {}   
    recordPosition(app)
    
    updateGameStatus(app)


def toggleMode(app):
    #cycle through mode 0 to 3
    app.modeIndex = (app.modeIndex + 1) % 4
    app.vsComputer = (app.modeIndex != 0)
    resetGame(app)

### GEOMETRY
def getCellLeftTop(app, row, col):
    cellWidth, cellHeight = getCellSize(app)
    cellLeft = app.boardLeft + col * cellWidth
    cellTop = app.boardTop + row * cellHeight
    return (cellLeft, cellTop)

def getCellSize(app):
    cellWidth = app.boardWidth / app.cols
    cellHeight = app.boardHeight / app.rows
    return (cellWidth, cellHeight)

def getCell(app, x, y):
    if not pointInBoard(app, x, y):
        return (None, None)

    cellWidth, cellHeight = getCellSize(app)
    col = int((x - app.boardLeft) // cellWidth)
    row = int((y - app.boardTop) // cellHeight)

    if 0 <= row < app.rows and 0 <= col < app.cols:
        return (row, col)
    else:
        return (None, None)


def pointInBoard(app, x, y):
    return (app.boardLeft <= x <= app.boardLeft + app.boardWidth and
            app.boardTop  <= y <= app.boardTop + app.boardHeight)


def pointInModeButton(app, x, y):
    x2 = app.modeButtonRight
    x1 = x2 - app.modeButtonWidth
    y1 = app.modeButtonTop
    y2 = y1 + app.modeButtonHeight
    return (x1 <= x <= x2) and (y1 <= y <= y2)


### DRAW FUNCTIONS
def drawBoard(app):
    for row in range(app.rows):
        for col in range(app.cols):
            if (row + col) % 2 == 0:
                color = "white"
            else:
                color = "brown"
            drawCell(app, row, col, color)

def drawBoardBorder(app):
  # draw the board outline (with double-thickness):
  drawRect(app.boardLeft, app.boardTop, app.boardWidth, app.boardHeight,
           fill=None, border='black',
           borderWidth=2*app.cellBorderWidth)

def drawCell(app, row, col, color):
    cellLeft, cellTop = getCellLeftTop(app, row, col)
    cellWidth, cellHeight = getCellSize(app)
    drawRect(cellLeft, cellTop, cellWidth, cellHeight,
             fill= color, border='black',
             borderWidth=app.cellBorderWidth)

def drawPieces(app):
    cellWidth, cellHeight = getCellSize(app)

    for row in range(app.rows):
        for col in range(app.cols):
            piece = app.gs.board[row][col]
            if piece is None:
                continue

            text = getPieceSymbol(piece)

            cellLeft, cellTop = getCellLeftTop(app, row, col)
            cx = cellLeft + cellWidth / 2
            cy = cellTop + cellHeight / 2

            drawLabel(text, cx, cy,
                      size=40, bold=True, fill='black', font= 'Arial Unicode MS')

def getPieceSymbol(piece):
    if piece is None:
        return ''

    whiteSymbols = {
        'pawn':   '♙',
        'knight': '♘',
        'bishop': '♗',
        'rook':   '♖',
        'queen':  '♕',
        'king':   '♔',
    }
    blackSymbols = {
        'pawn':   '♟',
        'knight': '♞',
        'bishop': '♝',
        'rook':   '♜',
        'queen':  '♛',
        'king':   '♚',
    }

    if piece.color == 'white':
        return whiteSymbols.get(piece.kind, '')
    else:
        return blackSymbols.get(piece.kind, '')

def drawSelection(app):
    if app.selectedSquare is None:
        return 
    
    row, col = app.selectedSquare
    cellLeft, cellTop = getCellLeftTop(app, row, col)
    cellWidth, cellHeight = getCellSize(app)

    drawRect(cellLeft, cellTop, cellWidth, cellHeight, fill = None, border = 'yellow', borderWidth = 4)

    #highlight possible moves
    for move in movesFromSquare(app, row, col):
        endLeft, endTop = getCellLeftTop(app, move.endRow, move.endCol)
        cx = endLeft + cellWidth / 2
        cy = endTop + cellHeight / 2
        r = min(cellWidth, cellHeight) * 0.15
        drawCircle(cx, cy, r, fill='yellow', opacity=60)

def movesFromSquare(app, row, col):
    result = []
    for move in app.validMoves:
        if move.startRow == row and move.startCol == col:
            result.append(move)
    return result

def drawHeader(app):
    # background bar
    drawRect(0, 0, app.width, 80, fill='lightGray', border=None)

    # status message (left side)
    drawLabel(app.statusMessage, 40, 40,
              align='left', size=20, bold=True)

    # mode toggle button (right side)
    x2 = app.modeButtonRight
    x1 = x2 - app.modeButtonWidth
    y1 = app.modeButtonTop
    y2 = y1 + app.modeButtonHeight

    drawRect(x1, y1, app.modeButtonWidth, app.modeButtonHeight,
             fill='white', border='black', borderWidth=2)

    if app.modeIndex == 0:
        modeText = 'Mode: Player vs Player'
    elif app.modeIndex == 1:
        modeText = 'Mode: Easy (AI depth 1)'
    elif app.modeIndex == 2:
        modeText = 'Mode: Medium (AI depth 2)'
    else:
        modeText = 'Mode: Hard (AI depth 3)'

    drawLabel(modeText, (x1 + x2) / 2, (y1 + y2) / 2,
              size=14, align='center')

def drawPromotionUI(app):
    if not app.promotionPending:
        return

    x1 = app.boardLeft + app.boardWidth + 5
    y1 = app.boardTop - 5
    w  = 90
    h  = 4 * 50   # enough for 4 buttons + gaps
    drawRect(x1, y1, w, h, fill='lightGray', opacity=70, border='black')

    # draw button
    for button in app.promotionButtons:
        bx, by, bw, bh = button['x1'], button['y1'], button['w'], button['h']
        label = button['label']
        drawRect(bx, by, bw, bh, fill='white', border='black', borderWidth=2)
        drawLabel(label, bx + bw/2, by + bh/2,
                  size=20, bold=True)

def main():
    runApp()

main()