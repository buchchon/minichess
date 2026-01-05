###THIS FILE IS JUST TO STORE PIECE DATA

class Piece: #store each piece data
    def __init__(self, kind, color, row, col, hasMoved=False, value = None): 
        self.kind = kind 
        self.color = color 
        self.col = col 
        self.row = row
        self.hasMoved = hasMoved
        
        
        values = {
            "pawn": 1,
            "knight": 3,
            "bishop": 3,
            "rook": 5,
            "queen": 9,
            "king": 0
        }
        self.value = values.get(kind, 0) if value is None else value
    
    def __repr__(self):
        return f"{self.color[0].upper()}{self.kind[0].upper()}({self.row},{self.col})"
    
    
    def copy(self): #for ai/bot
        return Piece(self.kind, self.color, self.row, self.col, hasMoved=self.hasMoved, value=self.value)

    def setPosition(self, row, col): #update new position of piece
        self.row = row
        self.col = col
