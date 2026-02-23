# visualizer.py
import sys
import matplotlib.pyplot as plt

def read_city_file(filepath):
    """Parses the .city file to get grid dimensions, lines, and popular cells."""
    with open(filepath, 'r') as f:
        lines = f.readlines()
        
    scenario = int(lines[0].strip())
    parts = list(map(int, lines[1].strip().split()))
    
    N, M, K = parts[0], parts[1], parts[2]
    
    metro_lines = []
    for i in range(K):
        line_parts = list(map(int, lines[2 + i].strip().split()))
        start = (line_parts[0], line_parts[1])
        end = (line_parts[2], line_parts[3])
        metro_lines.append({'start': start, 'end': end})
        
    popular_cells = []
    if scenario == 2:
        pop_parts = list(map(int, lines[2 + K].strip().split()))
        for i in range(0, len(pop_parts), 2):
            popular_cells.append((pop_parts[i], pop_parts[i+1]))
            
    return N, M, metro_lines, popular_cells

def read_metromap_file(filepath):
    """Parses the .metromap file to get the path for each line."""
    paths = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                stripped_line = line.strip()
                if stripped_line == "0": # Handle unsatisfiable case
                    return None
                # Remove the trailing '0' and split by spaces
                moves = stripped_line.split(' ')[:-1]
                paths.append(moves)
    except FileNotFoundError:
        return None
    return paths

def trace_path(start_pos, moves):
    """Converts a sequence of moves into a list of (x, y) coordinates."""
    path_coords = [start_pos]
    x, y = start_pos
    
    move_map = {'R': (1, 0), 'L': (-1, 0), 'U': (0, -1), 'D': (0, 1)}
    
    for move in moves:
        if move in move_map:
            dx, dy = move_map[move]
            x, y = x + dx, y + dy
            path_coords.append((x, y))
            
    return path_coords

def visualize_map(N, M, metro_lines, popular_cells, paths):
    """Creates and displays the metro map using Matplotlib."""
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Define colors for the metro lines
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
              '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']

    # 1. Plot Popular Cells
    if popular_cells:
        px = [cell[0] for cell in popular_cells]
        py = [cell[1] for cell in popular_cells]
        ax.scatter(px, py, marker='*', s=250, color='gold', zorder=3, label='Popular Cells')

    # 2. Plot Metro Lines and Stations
    for i, line_info in enumerate(metro_lines):
        start_pos = line_info['start']
        end_pos = line_info['end']
        line_color = colors[i % len(colors)]
        
        # Plot path if available
        if paths and i < len(paths):
            path_coords = trace_path(start_pos, paths[i])
            path_x = [p[0] for p in path_coords]
            path_y = [p[1] for p in path_coords]
            ax.plot(path_x, path_y, color=line_color, linewidth=3, label=f'Line {i}', zorder=2)
        
        # Plot start (circle) and end (square) stations
        ax.plot(start_pos[0], start_pos[1], 'o', color=line_color, markersize=10, zorder=3, markeredgecolor='black')
        ax.plot(end_pos[0], end_pos[1], 's', color=line_color, markersize=10, zorder=3, markeredgecolor='black')

    # Configure the grid and axes
    ax.set_xticks(range(N))
    ax.set_yticks(range(M))
    ax.set_xlim(-0.5, N - 0.5)
    ax.set_ylim(-0.5, M - 0.5)
    ax.set_aspect('equal', adjustable='box')
    ax.grid(True)
    ax.invert_yaxis() # Set (0,0) to be the top-left corner
    
    ax.set_title("Metro Map Visualization", fontsize=16)
    ax.legend()
    plt.show()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python visualizer.py <path_to_city_file> <path_to_metromap_file>")
        sys.exit(1)
        
    city_file = sys.argv[1]
    metromap_file = sys.argv[2]
    
    try:
        N, M, metro_lines, popular_cells = read_city_file(city_file)
        paths = read_metromap_file(metromap_file)
        
        if paths is None:
            print(f"Metromap file '{metromap_file}' not found or problem is UNSATISFIABLE.")
        else:
            visualize_map(N, M, metro_lines, popular_cells, paths)
            
    except FileNotFoundError:
        print(f"Error: City file '{city_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)