#!/usr/bin/env python3
import sys
import os
from collections import namedtuple
from itertools import combinations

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

class VarManager:
    """Manages the mapping from descriptive variable names to integer literals for the SAT solver."""
    def __init__(self):
        self.var_count = 0
        self.var_map = {}

    def get(self, *args):
        """Gets the integer for a variable name, creating it if it doesn't exist."""
        name = tuple(args)
        if name not in self.var_map:
            self.var_count += 1
            self.var_map[name] = self.var_count
        return self.var_map[name]

    def save_map(self, path):
        """Saves the variable map to a file for the decoder to use."""
        with open(path, 'w') as f:
            for name, number in self.var_map.items():
                # Convert tuple name to a string for saving
                str_name = " ".join(map(str, name))
                f.write(f"{number}:{str_name}\n")

# --- SAT Encoding Helper Functions ---

def encode_at_most_one(literals, clauses, condition_lit=None):
    prefix = [condition_lit] if condition_lit else []
    for i in range(len(literals)):
        for j in range(i + 1, len(literals)):
            clauses.append(prefix + [-literals[i], -literals[j]])

def encode_exactly_one(literals, clauses, condition_lit=None):
    prefix = [condition_lit] if condition_lit else []
    clauses.append(prefix + literals)
    encode_at_most_one(literals, clauses, condition_lit)

def encode_at_most_k(lits, k, v, clauses, debug_prefix=""):
    n = len(lits)
    if k < 0:
        for lit in lits: clauses.append([-lit])
        return
    if n <= k: return
    s = [[v.get(f's_{debug_prefix}', i, j) for j in range(k + 1)] for i in range(n)]
    clauses.append([-lits[0], s[0][0]])
    for j in range(1, k + 1): clauses.append([-s[0][j]])
    for i in range(1, n):
        clauses.extend([[-s[i-1][0], s[i][0]], [-lits[i], s[i][0]], [s[i-1][0], lits[i], -s[i][0]]])
        for j in range(1, k + 1):
            clauses.extend([[-s[i-1][j], s[i][j]], [-s[i-1][j-1], -lits[i], s[i][j]], [s[i-1][j], s[i-1][j-1], -s[i][j]], [s[i-1][j], lits[i], -s[i][j]]])
    clauses.append([-s[n-1][k]])

def main():
    """Main execution function for the encoder."""
    if len(sys.argv) != 4:
        print("Usage: python encoder.py <city_file> <sat_input_file> <varmap_file>", file=sys.stderr)
        sys.exit(1)
    
    city_file, sat_input_file, varmap_file = sys.argv[1], sys.argv[2], sys.argv[3]
    spec = parse_city(city_file)
    
    N, M, K, J = spec.N, spec.M, spec.K, spec.J
    v = VarManager()
    clauses = []

    # --- Path Definition and Logic Constraints ---
    for k in range(K):
        start_node = (spec.starts[k][1], spec.starts[k][0])
        end_node = (spec.ends[k][1], spec.ends[k][0])
        
        for r_node in range(M):
            for c_node in range(N):
                node = (r_node, c_node)
                if r_node < M - 1:
                    neighbor = (r_node + 1, c_node)
                    clauses.append([-v.get('succ', k, node, neighbor), -v.get('succ', k, neighbor, node)])
                if c_node < N - 1:
                    neighbor = (r_node, c_node + 1)
                    clauses.append([-v.get('succ', k, node, neighbor), -v.get('succ', k, neighbor, node)])

        for r in range(M):
            for c in range(N):
                node = (r,c)
                on_var = v.get('on', k, r, c)
                neighbors = [(r+dr,c+dc) for dr,dc in [(0,1),(0,-1),(1,0),(-1,0)] if 0<=r+dr<M and 0<=c+dc<N]
                successors = [v.get('succ', k, node, n) for n in neighbors]
                predecessors = [v.get('succ', k, p, node) for p in neighbors]

                clauses.append([-on_var] + successors + predecessors)
                for s in successors: clauses.append([-s, on_var])
                for p in predecessors: clauses.append([-p, on_var])
                
                if node == start_node:
                    clauses.append([on_var])
                    encode_exactly_one(successors, clauses)
                    for p in predecessors: clauses.append([-p])
                elif node == end_node:
                    clauses.append([on_var])
                    encode_exactly_one(predecessors, clauses)
                    for s in successors: clauses.append([-s])
                else:
                    encode_exactly_one(successors, clauses, condition_lit=-on_var)
                    encode_exactly_one(predecessors, clauses, condition_lit=-on_var)
                    for s in successors: clauses.append([on_var, -s])
                    for p in predecessors: clauses.append([on_var, -p])

    # --- Uniqueness and Collision Constraints ---
    for r in range(M):
        for c in range(N):
            encode_at_most_one([v.get('on', k, r, c) for k in range(K)], clauses)
    
    # --- Turn Constraints ---
    for k in range(K):
        turn_vars = []
        start_node=(spec.starts[k][1],spec.starts[k][0])
        end_node=(spec.ends[k][1],spec.ends[k][0])
        for r in range(M):
            for c in range(N):
                node = (r,c)
                if node in (start_node, end_node): continue
                
                on_var = v.get('on', k, r, c)
                preds_h=[v.get('succ',k,(r,c_p),node) for c_p in (c-1,c+1) if 0<=c_p<N]
                preds_v=[v.get('succ',k,(r_p,c),node) for r_p in (r-1,r+1) if 0<=r_p<M]
                succs_h=[v.get('succ',k,node,(r,c_s)) for c_s in (c-1,c+1) if 0<=c_s<N]
                succs_v=[v.get('succ',k,node,(r_s,c)) for r_s in (r-1,r+1) if 0<=r_s<M]
                if not all((preds_h,preds_v,succs_h,succs_v)): continue
                
                turn_var=v.get('turn',k,r,c); turn_vars.append(turn_var)
                clauses.append([-turn_var, on_var])

                pred_h=v.get('ph',k,r,c); clauses.extend([[-on_var,-pred_h]+preds_h, *[[-on_var,pred_h,-p] for p in preds_h]])
                pred_v=v.get('pv',k,r,c); clauses.extend([[-on_var,-pred_v]+preds_v, *[[-on_var,pred_v,-p] for p in preds_v]])
                succ_h=v.get('sh',k,r,c); clauses.extend([[-on_var,-succ_h]+succs_h, *[[-on_var,succ_h,-s] for s in succs_h]])
                succ_v=v.get('sv',k,r,c); clauses.extend([[-on_var,-succ_v]+succs_v, *[[-on_var,succ_v,-s] for s in succs_v]])
                case1=v.get('c1',k,r,c); clauses.extend([[-on_var,-case1,pred_h],[-on_var,-case1,succ_v],[-on_var,case1,-pred_h,-succ_v]])
                case2=v.get('c2',k,r,c); clauses.extend([[-on_var,-case2,pred_v],[-on_var,-case2,succ_h],[-on_var,case2,-pred_v,-succ_h]])
                clauses.extend([[-on_var,-turn_var,case1,case2],[-on_var,turn_var,-case1],[-on_var,turn_var,-case2]])

        encode_at_most_k(turn_vars, J, v, clauses, f"turns_{k}")

    # --- Scenario 2 Constraints ---
    if spec.scenario == 2:
        for x, y in spec.popular:
            clauses.append([v.get('on', k, y, x) for k in range(K)])
    
    # --- Write output files ---
    with open(sat_input_file, 'w') as f:
        f.write(f"p cnf {v.var_count} {len(clauses)}\n")
        f.write("".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
    
    v.save_map(varmap_file)

if __name__ == "__main__":
    main()