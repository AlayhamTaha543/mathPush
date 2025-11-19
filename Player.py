class Player:
    """Represents the player"""
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
    
    def move(self, dx: int, dy: int):
        """Move player by offset"""
        self.x += dx
        self.y += dy
    
    def __repr__(self):
        return f"Player({self.x}, {self.y})"