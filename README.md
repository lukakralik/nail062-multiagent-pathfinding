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
    - $T_l = \max \left( \{ |s_{i,x} - t_{i,x}| + |s_{i,y} - t_{i,y}| \} \right)$
        - longest manhattan distance
    - $T_h = 4 \times min(M, N) \times 8 x max(M, N)$
        - under assumption that $min(m, n) >= 3$
    - iterate for $T = T_l, \dots, T_h$, break at first SAT
- if SAT not reached at `T=T_high` => UNSAT

## High level solution

### Encoding

For each tuple $(x, y, a, t)$ there is a bijective mapping to a DIMACS id $\{1, \dots, M \cdot N \cdot K \cdot (T + 1)\}$ Later of which would be the trivial upper bound. Semantically, it corresponds to the agent `a` being at position `x`, `y` in time `t` if the variable with this ID is true. The translation is via

$(x, y, a, t) \to 1 + (((x \cdot N + y) \cdot K + a) \cdot (T + 1) + t)$

Further we will denote it as $(x, y, a, t)$ for clarity

### Constraints

- Each agent has exactly one starting position (time $0$) and one target position (time $T$).

$$\bigwedge_{a=0}^{K-1} (s_{a,x}, s_{a,y}, a, 0)$$
$$\bigwedge_{a=0}^{K-1} (t_{a,x}, t_{a,y}, a, T)$$

- Each agent can be present at exactly one position at a given time. This is realized via two constraints,
  enforcing at least one and at most one position.

            - Placed at some position and not present at two distinct positions:

    $$\bigwedge_{t=0}^{T} \bigwedge_{a=0}^{K-1} \left( \bigvee_{(x, y) \in V} (x, y, a, t) \right)$$

$$\bigwedge_{t=0}^{T} \bigwedge_{a=0}^{K-1} \bigwedge_{(x_1, y_1) < (x_2, y_2)} \left( \neg (x_1, y_1, a, t) \vee \neg (x_2, y_2, a, t) \right)$$

- Transitions are valid, $N(x, y)$ denotes valid neighbors
  $$\bigwedge_{t=0}^{T-1} \bigwedge_{a=0}^{K-1} \bigwedge_{(x_1, y_1) \in V} \left( \neg (x_1, y_1, a, t) \vee \left(\bigvee_{(x_2, y_2) \in N(x_1, y_1)} (x_2, y_2, a, t + 1)\right) \right)$$

- No two agents are present at the same position
  $$\bigwedge_{t=0}^{T} \bigwedge_{(x, y) \in V} \bigwedge_{a \neq b} \left( \neg (x, y, a, t) \vee \neg (x, y, b, t) \right)$$

- Agents are not allowed to "swap" their positions in one time step, the $(x_1, y_1), (x_2, y_2)$ have to differ by exactly one in total to be valid neighbors
  $$\bigwedge_{t=0}^{T-1} \bigwedge_{\substack{(x_1, y_1), (x_2, y_2)}} \bigwedge_{a \neq b} \left( \neg (x_1, y_1, a, t) \vee \neg (x_2, y_2, a, t + 1) \vee \neg (x_2, y_2, b, t) \vee \neg (x_1, y_1, b, t + 1) \right)$$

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

Only a single run was performed for each input size, which is worth improving to get a more telling benchmark.

The idea behind constructing a large valid input was looping through a 'snake' shaped dense graph. A helper tool `snake.py` is presented along those inputs. The agent count is exactly one less than $M \times N$.

| M=N | #Agents | Time [s] | Makespan |
| :-- | :-----: | -------: | -------: |
| 2   |    3    |     0.07 |        2 |
| 3   |    8    |     0.10 |        5 |
| 4   |   15    |     0.39 |        5 |
| 5   |   24    |     18.0 |        7 |
| 6   |   35    |  timeout |      N/A |
| 7   |   48    |  timeout |      N/A |
