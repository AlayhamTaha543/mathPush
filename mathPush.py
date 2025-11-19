import json
from Game import Game

def load_level_from_json(filename: str) -> dict:
    """Convert teacher's JSON format to game's level format"""
    
    with open(filename, 'r') as f:
        data = json.load(f)
    
    level = {
        'level': 1,
        'width': data['cols'],
        'height': data['rows'],
        'walls': [],
        'blocks': [],
        'barricades': [],
        'player_start': None,
        'goal_position': None
    }
    
    for cell in data['cells']:
        x = cell['col']  # Convert col to x
        y = cell['row']  # Convert row to y
        cell_type = cell['type']
        
        if cell_type == 'agent':
            level['player_start'] = (x, y)
        elif cell_type == 'target':
            level['goal_position'] = (x, y)
        elif cell_type == 'number':
            level['blocks'].append({
                'type': 'number',
                'value': cell['number'],
                'x': x,
                'y': y
            })
        elif cell_type == 'operation':
            level['blocks'].append({
                'type': 'operator',
                'value': cell['operation'],
                'x': x,
                'y': y
            })
        elif cell_type == 'door':
            level['barricades'].append({
                'value': cell['value'],
                'x': x,
                'y': y
            })
        elif cell_type == 'block':
            level['walls'].append((x, y))
    
    return level


if __name__ == "__main__":
    # Option 1: Load from JSON file
    level = load_level_from_json('field5.json')
    game = Game([level])
    game.run()