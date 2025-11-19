
from typing import List
from GameState import GameState
class Game:
    """Main game controller"""
    def __init__(self, levels: List[dict]):
        self.levels = levels
        self.current_level = 1
        self.state = None
        self.load_level(0)
    
    def load_level(self, level_index: int):
        """Load a specific level"""
        if 0 <= level_index < len(self.levels):
            self.current_level = level_index
            self.state = GameState(self.levels[level_index])
    
    def render(self):
        """Render the game board to terminal"""
        print("\n" * 2)
        print(f"=== MATH PUSH - Level {self.state.level_num} ===")
        
        # Show barricade status
        locked_barricades = [b for b in self.state.barricades if not b.is_unlocked]
        if locked_barricades:
            targets = ", ".join(str(b.value) for b in locked_barricades)
            print(f"Targets to unlock: {targets}")
        else:
            print("All barricades UNLOCKED!")
        
        print()
        
        for y in range(self.state.height):
            row = ""
            for x in range(self.state.width):
                cell = self.state.get_cell(x, y)
                # Format barricades to stand out
                if cell.startswith('['):
                    row += cell.ljust(4)
                else:
                    row += f" {cell} "
            print(row)
        
        print("\nControls: WASD to move, U to undo, R to restart, Q to quit")
        print("Push number and operator blocks to form expressions!")
        print("Match the expressions to the barricade numbers to unlock them!")
    
    def handle_input(self, key: str):
        """Handle player input"""
        key = key.lower()
        
        if key in ['w', 'a', 's', 'd']:
            self.state.move_player(key)
        elif key == 'u':
            if not self.state.undo():
                print("Nothing to undo!")
        elif key == 'r':
            self.load_level(self.current_level)
        elif key == 'q':
            return False
        
        return True
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            self.render()
            
            if self.state.is_won():
                print("\n🎉 LEVEL COMPLETE! 🎉")
                if self.current_level < len(self.levels) - 1:
                    input("Press Enter for next level...")
                    self.load_level(self.current_level + 1)
                else:
                    print("You beat all levels! Thanks for playing!")
                    break
            
            user_input = input("\nYour move: ").strip().lower()
            
            if not user_input:
                continue
            
            running = self.handle_input(user_input[0])
        
        print("\nThanks for playing Math Push!")

