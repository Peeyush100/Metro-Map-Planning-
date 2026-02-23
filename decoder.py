#!/usr/bin/env python3
import sys
from collections import namedtuple

# Data structure to hold the parsed city file information
MetroSpec = namedtuple(
    'MetroSpec', ['scenario', 'N', 'M', 'K', 'J', 'P', 'starts', 'ends', 'popular'])

def parse_city(path):
    """Parses a .city file and returns a MetroSpec object."""
    with open(path, 'r') as f: lines = [ln.strip() for ln in f.readlines() if ln.strip()]
    scenario = int(lines[0])
    params = list(map(int, lines[1].split()))
    if scenario == 1: N, M, K, J = params; P = 0
    else: N, M, K, J, P = params
    starts, ends = [], []
    for i in range(K):
        sx, sy, ex, ey = map(int, lines[2+i].split())
        starts.append((sx, sy)); ends.append((ex, ey))
    popular = []
    if scenario == 2:
        pop_coords = list(map(int, lines[2+K].split()))
        for i in range(0, len(pop_coords), 2): popular.append((pop_coords[i], pop_coords[i+1]))
    return MetroSpec(scenario, N, M, K, J, P, starts, ends, popular)

def load_varmap(path):
    """
    Loads the variable map and creates a reverse mapping from integer to name.
    This version is more robust and cleans the input string before parsing.
    """
    reverse_map = {}
    with open(path, 'r') as f:
        for line in f:
            number, str_name = line.strip().split(':', 1)
            
            # --- FIX STARTS HERE ---
            # Sanitize the string to handle formats like "'succ' 0 (1, 2) (1, 3)"
            # by turning them into "succ 0 1 2 1 3"
            cleaned_name = str_name.replace("'", "").replace("(", "").replace(")", "").replace(",", "")
            name_parts = cleaned_name.split()
            # --- FIX ENDS HERE ---
            
            for i in range(1, len(name_parts)):
                try: name_parts[i] = int(name_parts[i])
                except ValueError: pass
            
            if name_parts[0] == 'succ':
                 # Reconstruct the coordinate tuples
                 name_parts[2] = (name_parts[2], name_parts[3])
                 name_parts[3] = (name_parts[4], name_parts[5])
                 del name_parts[4:6]

            reverse_map[int(number)] = tuple(name_parts)
    return reverse_map

def main():
    """Main execution function for the decoder."""
    if len(sys.argv) != 5:
        print("Usage: python decoder.py <city_file> <sat_output_file> <varmap_file> <metromap_file>", file=sys.stderr)
        sys.exit(1)

    city_file, sat_output_file, varmap_file, metromap_file = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]

    try:
        spec = parse_city(city_file)
        rev_varmap = load_varmap(varmap_file)

        with open(sat_output_file, 'r') as f:
            status = f.readline().strip()
            # MiniSat typically outputs SAT or UNSAT on the first line of the output file.
            if status == "UNSAT":
                with open(metromap_file, 'w') as out_f:
                    out_f.write("0\n")
                sys.exit(0)
            
            # The second line contains the satisfying assignment
            model = {int(var) for var in f.readline().strip().split() if int(var) > 0}

        solution = {}
        N, M, K = spec.N, spec.M, spec.K

        # Build a map of successors for easy path traversal
        succ_map = {}
        for var_int in model:
            if var_int in rev_varmap:
                var_name = rev_varmap[var_int]
                if var_name and var_name[0] == 'succ':
                    _, k, u, v = var_name
                    if k not in succ_map: succ_map[k] = {}
                    succ_map[k][u] = v

        for k in range(K):
            moves = []
            r, c = spec.starts[k][1], spec.starts[k][0]
            end_r, end_c = spec.ends[k][1], spec.ends[k][0]
            
            # Reconstruct the path by following the successor variables
            for _ in range(N * M + 1): # Safety break to prevent infinite loops
                current_node = (r, c)
                if current_node == (end_r, end_c):
                    break

                # If no successor is found in the model, the path is broken.
                if k not in succ_map or current_node not in succ_map[k]:
                     solution = None
                     break

                next_node = succ_map[k][current_node]
                dr, dc = next_node[0] - r, next_node[1] - c

                move_map = {(0, 1): 'R', (0, -1): 'L', (1, 0): 'D', (-1, 0): 'U'}
                moves.append(move_map[(dr, dc)])
                r, c = next_node
            else: # This 'else' triggers if the for-loop finishes without 'break'
                 solution = None

            if solution is None: break
            solution[k] = moves
        
        with open(metromap_file, 'w') as f:
            if solution is None:
                f.write("0\n")
            else:
                for k in sorted(solution.keys()):
                    f.write(" ".join(solution[k]) + " 0\n")

    except Exception as e:
        print(f"An unexpected Python error occurred: {e}", file=sys.stderr)
        with open(metromap_file, 'w') as f:
            f.write("0\n")
        sys.exit(1)

if __name__ == "__main__":
    main()