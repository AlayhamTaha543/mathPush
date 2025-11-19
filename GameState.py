import copy
from Block import Block, BarricadeBlock
from Player import Player
from typing import List, Tuple, Optional

class GameState:
    """Main game state manager"""
    def __init__(self, level_data: dict):
        self.width = level_data['width']
        self.height = level_data['height']
        self.board = self._create_board(level_data['walls'])
        self.blocks = self._create_blocks(level_data['blocks'])
        self.barricades = self._create_barricades(level_data['barricades'])
        self.player = Player(*level_data['player_start'])
        self.goal_pos = level_data['goal_position']
        self.move_history = []  # Stack for undo
        self.level_num = level_data.get('level', 1)
        
    def _create_board(self, walls: List[Tuple[int, int]]) -> List[List[str]]:
        """Create empty board with walls"""
        board = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        for x, y in walls:
            board[y][x] = '#'
        return board
    
    def _create_blocks(self, blocks_data: List[dict]) -> List[Block]:
        """Create block objects from data"""
        return [Block(b['type'], b['value'], b['x'], b['y']) for b in blocks_data]
    
    def _create_barricades(self, barricades_data: List[dict]) -> List[BarricadeBlock]:
        """Create barricade objects from data"""
        return [BarricadeBlock(b['value'], b['x'], b['y']) for b in barricades_data]
    
    def get_cell(self, x: int, y: int) -> str:
        """Get what's at a specific cell"""
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return '#'
        
        # Check if player is here
        if self.player.x == x and self.player.y == y:
            return 'P'
        
        # Check if any movable block is here
        for block in self.blocks:
            if block.x == x and block.y == y:
                return str(block.value)
        
        # Check if any barricade is here (and not unlocked)
        for barricade in self.barricades:
            if barricade.x == x and barricade.y == y and not barricade.is_unlocked:
                return f"[{barricade.value}]"
        
        # Check if goal is here
        if self.goal_pos == (x, y):
            return 'G'
        
        return self.board[y][x]
    
    def get_block_at(self, x: int, y: int) -> Optional[Block]:
        """Get movable block at position, if any"""
        for block in self.blocks:
            if block.x == x and block.y == y:
                return block
        return None
    
    def get_barricade_at(self, x: int, y: int) -> Optional[BarricadeBlock]:
        """Get barricade at position, if any"""
        for barricade in self.barricades:
            if barricade.x == x and barricade.y == y and not barricade.is_unlocked:
                return barricade
        return None
    
    def is_valid_position(self, x: int, y: int) -> bool:
        """Check if position is valid (not wall, in bounds)"""
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        return self.board[y][x] != '#'
    
    def save_state(self):
        """Save current state for undo"""
        state = {
            'blocks': copy.deepcopy(self.blocks),
            'barricades': copy.deepcopy(self.barricades),
            'player': Player(self.player.x, self.player.y)
        }
        self.move_history.append(state)
    
    def undo(self) -> bool:
        """Undo last move"""
        if not self.move_history:
            return False
        
        state = self.move_history.pop()
        self.blocks = state['blocks']
        self.barricades = state['barricades']
        self.player = state['player']
        return True
    
    def can_push_blocks(self, start_x: int, start_y: int, dx: int, dy: int) -> Tuple[bool, List[Block]]:
        """Check if a chain of blocks can be pushed in direction"""
        blocks_to_push = []
        current_x, current_y = start_x, start_y
        
        # Collect all blocks in the push direction
        while True:
            block = self.get_block_at(current_x, current_y)
            if not block:
                break
            blocks_to_push.append(block)
            current_x += dx
            current_y += dy
        
        # Check if the final position is valid
        if not blocks_to_push:
            return False, []
        
        # The position after all blocks must be empty
        final_x = blocks_to_push[-1].x + dx
        final_y = blocks_to_push[-1].y + dy
        
        if not self.is_valid_position(final_x, final_y):
            return False, []
        
        # Can't push onto barricades
        if self.get_barricade_at(final_x, final_y):
            return False, []
        
        # Can't push onto goal
        if (final_x, final_y) == self.goal_pos:
            return False, []
        
        # Can't push onto another block
        if self.get_block_at(final_x, final_y):
            return False, []
        
        return True, blocks_to_push
    
    def push_blocks(self, blocks: List[Block], dx: int, dy: int):
        """Push multiple blocks in a direction"""
        # Push from the farthest block first to avoid overlap
        for block in reversed(blocks):
            block.x += dx
            block.y += dy
    
    def move_player(self, direction: str) -> bool:
        """Move player in direction (w/a/s/d)"""
        directions = {
            'w': (0, -1),  # up
            's': (0, 1),   # down
            'a': (-1, 0),  # left
            'd': (1, 0)    # right
        }
        
        if direction not in directions:
            return False
        
        dx, dy = directions[direction]
        new_x = self.player.x + dx
        new_y = self.player.y + dy
        
        # Check if new position is valid
        if not self.is_valid_position(new_x, new_y):
            return False
        
        # Check if there's a barricade
        if self.get_barricade_at(new_x, new_y):
            return False  # Can't move through locked barricades
        
        # Check if there are blocks to push
        can_push, blocks_to_push = self.can_push_blocks(new_x, new_y, dx, dy)
        
        if blocks_to_push:
            if can_push:
                self.save_state()
                self.push_blocks(blocks_to_push, dx, dy)
                self.player.move(dx, dy)
                self.check_all_expressions()
                return True
            else:
                return False  # Can't push blocks
        if self.get_block_at(new_x, new_y):
            return False # There's a block but we couldn't push it
        
        # Move player
        self.save_state()
        self.player.move(dx, dy)
        return True
    
    def get_connected_blocks(self, start_block: Block, visited: set) -> List[Block]:
        """Get all blocks connected horizontally or vertically (forming a line or group)"""
        if id(start_block) in visited:
            return []
        
        chain = [start_block]
        visited.add(id(start_block))
        
        # Check all 4 directions
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            adjacent = self.get_block_at(start_block.x + dx, start_block.y + dy)
            if adjacent and id(adjacent) not in visited:
                chain.extend(self.get_connected_blocks(adjacent, visited))
        
        return chain
    
    def check_all_expressions(self):
        """Check all possible expressions and unlock matching barricades"""
        visited = set()
        
        for block in self.blocks:
            if id(block) in visited:
                continue
            
            chain = self.get_connected_blocks(block, visited)
            
            if len(chain) >= 3:  # Need at least num op num
                # Try horizontal expression (left to right)
                self.try_evaluate_line(chain, horizontal=True)
                # Try vertical expression (top to bottom)
                self.try_evaluate_line(chain, horizontal=False)
    
    def try_evaluate_line(self, chain: List[Block], horizontal: bool):
        """Try to evaluate a line of blocks (horizontal or vertical)"""
        # Sort chain by x (horizontal) or y (vertical)
        if horizontal:
            sorted_chain = sorted(chain, key=lambda b: b.x)
            # Check if they're in the same row
            if len(set(b.y for b in sorted_chain)) > 1:
                return
            # Check if they're contiguous
            for i in range(len(sorted_chain) - 1):
                if sorted_chain[i+1].x - sorted_chain[i].x != 1:
                    return
        else:
            sorted_chain = sorted(chain, key=lambda b: b.y)
            # Check if they're in the same column
            if len(set(b.x for b in sorted_chain)) > 1:
                return
            # Check if they're contiguous
            for i in range(len(sorted_chain) - 1):
                if sorted_chain[i+1].y - sorted_chain[i].y != 1:
                    return
        
        try:
            result = self.evaluate_expression(sorted_chain)
            # Check if this matches any barricade
            for barricade in self.barricades:
                if not barricade.is_unlocked and result == barricade.value:
                    barricade.is_unlocked = True
        except:
            pass
    
    def evaluate_expression(self, chain: List[Block]) -> float:
        """Evaluate a chain of blocks as a math expression with proper operator precedence"""
        expr_parts = []
        skip_next = False
        
        for i, block in enumerate(chain):
            if skip_next:
                skip_next = False
                continue
                
            if block.type == 'number':
                # Check if next block is also a number (two-digit number)
                if i + 1 < len(chain) and chain[i + 1].type == 'number':
                    expr_parts.append(str(block.value) + str(chain[i+1].value))
                    skip_next = True
                else:
                    expr_parts.append(str(block.value))
            else:  # operator
                expr_parts.append(block.value)
        
        # Validate expression pattern (should start with number)
        if len(expr_parts) < 3:
            raise ValueError("Expression too short")
        
        if not expr_parts[0].replace('-', '').isdigit():
            raise ValueError("Must start with number")
        
        # First pass: Handle multiplication and division (higher precedence)
        i = 0
        while i < len(expr_parts):
            if i > 0 and i < len(expr_parts) - 1:
                op = expr_parts[i]
                if op == '*':
                    left = float(expr_parts[i - 1])
                    right = float(expr_parts[i + 1])
                    result = left * right
                    # Replace the three elements with the result
                    expr_parts = expr_parts[:i-1] + [str(result)] + expr_parts[i+2:]
                    i -= 1  # Adjust index after removal
                    continue
                elif op == '/':
                    left = float(expr_parts[i - 1])
                    right = float(expr_parts[i + 1])
                    if right == 0:
                        raise ValueError("Division by zero")
                    result = left / right
                    expr_parts = expr_parts[:i-1] + [str(result)] + expr_parts[i+2:]
                    i -= 1
                    continue
            i += 1
        
        # Second pass: Handle addition and subtraction (lower precedence)
        result = float(expr_parts[0])
        i = 1
        while i < len(expr_parts) - 1:
            op = expr_parts[i]
            num = float(expr_parts[i + 1])
            
            if op == '+':
                result += num
            elif op == '-':
                result -= num
            
            i += 2
        
        return result
    
    def are_all_barricades_unlocked(self) -> bool:
        """Check if all barricades are unlocked"""
        return all(b.is_unlocked for b in self.barricades)
    
    def is_won(self) -> bool:
        """Check if player reached the goal with all barricades unlocked"""
        return (self.player.x, self.player.y) == self.goal_pos and self.are_all_barricades_unlocked()
