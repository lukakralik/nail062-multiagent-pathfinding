# nail062-multiagent-pathfinding

- assuming valid inputs in the files specified

## Input specification

File format is following:

```
<grid width M ><grid height N>
<number of agents K>
#starting points and respective targets for agents i in 1..k#
<s_1_x> <s_1_y> <t_1_x> <t_1_y>
...
<s_k_x> <s_k_y> <t_k_x> <t_k_y>
```

- pro mrizkovy graf

## makespan objective

- each solution attempt works with some T but the optimum is not known in advance
- assume trivial bounds T_low, T_high
    - T*low = min*(i){|s_i_x - t_i_x| + |s_i_y - t_i_y|}
    - T_high = 4 x min(M, N) + 8 x max(M, N)
        - min(m, n) >= 3 (for the upper bound assumption)
    - iterate for T = T_low...T_high, break at first SAT

- if SAT not reached at T=T_high => UNSAT

## High level solution

- agents cannot share starts/targets => instant fail
- #agents <= grid size

- T >= longest triv path (s_i_x, s_i_y) --> (t_i_x, t_i_y)
- some 1xN edge cases where agents have to cross paths

# constraints

T+1 discrete time steps 0..T, each with its own graph:

- for two agents i, j and time t (i_x == j_x) and (i_y == j_y) <=> i==j
- each agent j is at (s_j_x, s_j_y) at step 0 and at (t_j_x, t_j_y) at step T
- agent j at time t+1 is present at the same field as in time t or on an adjacent field (5 options)
- agent i at x1, y1 at t cannot swap positions wtih agent j at x2, y2 at t (positions at t+1 CANNOT be x2, y2 and x1, y2 respecitvelyl)
