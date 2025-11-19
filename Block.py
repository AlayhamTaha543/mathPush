class Block:
    """Represents a movable block (number or operator)"""
    def __init__(self, block_type: str, value: any, x: int, y: int):
        self.type = block_type  
        self.value = value  
        self.x = x
        self.y = y
    
    def __repr__(self):
        return f"Block({self.type}, {self.value}, {self.x}, {self.y})"


class BarricadeBlock:
    """Represents a locked/barricade number block"""
    def __init__(self, value: int, x: int, y: int):
        self.value = value
        self.x = x
        self.y = y
        self.is_unlocked = False
    
    def __repr__(self):
        return f"Barricade({self.value}, {self.x}, {self.y})"
