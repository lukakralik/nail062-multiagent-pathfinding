# Multi-agent pathfinding problem

## Problem description

The grid graph version of the problem describes a set of $K$ agents navigating from their starting coordinates
to their target coordinates without producing collisions. Let $G = (V, E)$ of dimensions $M \times N$,
where $V = \{0, \dots, M-1\} \times \{0, \dots, N-1\}$ and edges connect adjacent cells.
Each agent $a \in \{0, \dots, K-1\}$ is assigned a unique start cell $s_a = (s_{a,x}, s_{a,y}) \in V$ and a unique target cell $t_a = (t_{a,x}, t_{a,y}) \in V$.

Time is discrete, in steps $t \in \{0, 1, \dots, T\}$. In each time increment, every agent may move to an adjacent vertex or keep its position.

## Input specification

It specifies the agent positions on an $M \times N$ grid.
Time or step count is not specified beforehand as this approach solves the makespan objective formulation, described below.


The input file format of files under `input/` is following:

```
<grid width M ><grid height N>
<number of agents K>
#starting points and respective targets for agents i in 1..k#
<s_1_x> <s_1_y> <t_1_x> <t_1_y>
...
<s_k_x> <s_k_y> <t_k_x> <t_k_y>
```

### Makespan objective

- each solution attempt works with a specified T but the optimum is not known in advance
- assume trivial bounds `T_l`, `T_h`
    - $T_l = max(\{|s_i_x - t_i_x| + |s_i_y - t_i_y|\})_i$
    - $T_h = 4 \times min(M, N) \times 8 x max(M, N)$
        - under assumption that $min(m, n) >= 3$
    - iterate for $T = T_l, \dots, T_h$, break at first SAT
- if SAT not reached at `T=T_high` => UNSAT

## High level solution

### Encoding

For each tuple $(x, y, a, t)$ there is a bijective mapping to a DIMACS id $\{1, \dots, M \cdot N \cdot K \cdot (T + 1)\}$ Later of which would be the trivial upper bound. Semantically, it corresponds to the agent `a` being at posi

### Constraints

T+1 discrete time steps 0..T, each with its own graph:

- for two agents i, j and time t (i_x == j_x) and (i_y == j_y) <=> i==j
- each agent j is at (s_j_x, s_j_y) at step 0 and at (t_j_x, t_j_y) at step T
- agent j at time t+1 is present at the same field as in time t or on an adjacent field (5 options)
- agent i at x1, y1 at t cannot swap positions wtih agent j at x2, y2 at t (positions at t+1 CANNOT be x2, y2 and x1, y2 respecitvelyl)

## User documentation

Basic usage:

```
main.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}]
```

Command-line options:

- `-h`, `--help` : Show a help message and exit.
- `-i INPUT`, `--input INPUT` : The instance file. Default: "input.in".
- `-o OUTPUT`, `--output OUTPUT` : Output file for the DIMACS format (i.e. the CNF formula).
- `-s SOLVER`, `--solver SOLVER` : The SAT solver to be used.
- `-v {0,1}`, `--verb {0,1}` : Verbosity of the SAT solver used.

### Example instances (under inputs/)

- `triv_sat.in`: Hand solvable instance which resolves as SAT
- `triv_notsat.in`: Hand solvable instance which resolves as UNSAT
- `nontriv_sat_demo.in`: Smaller version built on the same principle as the large input which times out
- `nontriv_sat_large.in`: Input which fails to finish under 10s but is SAT

## Experiments

The experiments were ran on Arch Linux 6.19.13 on CPU Intel i5-8265U (8) @ 3.900GHz.

The idea behind constructing a large valid input was looping through a 'snake' shaped dense graph.
