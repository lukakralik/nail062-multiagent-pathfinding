#!/usr/bin/python
import argparse
from dataclasses import dataclass
from typing import Any
import subprocess


@dataclass
class Instance:
    agent_count: int
    starts: list[tuple[int, int]]
    targets: list[tuple[int, int]]
    grid_dims: tuple[int, int]
    step_count: int = 0


def load_instance(input_file_name: str) -> Instance:
    starts = []
    targets = []
    with open(input_file_name, "r") as file:
        m, n = map(int, file.readline().split())
        k = int(file.readline())
        #        t = int(file.readline())
        for _ in range(k):
            sx, sy, tx, ty = map(int, file.readline().split())
            starts.append((sx, sy))
            targets.append((tx, ty))

    return Instance(agent_count=k, starts=starts, targets=targets, grid_dims=(m, n))


def encode(
    instance: Instance,
) -> tuple[list[list[int]], int, dict[int, tuple[int, int, int, int]]]:
    clauses = []  # unique DIMACS identifier for ((x, y) agent, time) combination
    grid = [
        (x, y)
        for x in range(instance.grid_dims[0])
        for y in range(instance.grid_dims[1])
    ]

    deground = {}

    def ground(
        x: int, y: int, a: int, t: int
    ):  # found this approahc under the name "stride formula"
        var_id = 1 + (
            ((x * instance.grid_dims[1] + y) * instance.agent_count + a)
            * (instance.step_count + 1)
            + t
        )
        deground[var_id] = (x, y, a, t)
        return var_id

    for a, ((sx, sy), (tx, ty)) in enumerate(zip(instance.starts, instance.targets)):
        clauses.append([ground(sx, sy, a, 0)])
        clauses.append([ground(tx, ty, a, instance.step_count)])

    for t in range(instance.step_count + 1):
        for a in range(instance.agent_count):
            clauses.append([ground(x, y, a, t) for x, y in grid])
            for i, (x1, y1) in enumerate(grid):
                for x2, y2 in grid[i + 1 :]:
                    clauses.append([-ground(x1, y1, a, t), -ground(x2, y2, a, t)])

    for x, y in grid:
        for a in range(instance.agent_count):
            for t in range(instance.step_count):
                transitions = [  # as an implication
                    -ground(x, y, a, t),
                    ground(x, y, a, t + 1),
                ]

                if x > 0:
                    transitions.append(ground(x - 1, y, a, t + 1))
                if y > 0:
                    transitions.append(ground(x, y - 1, a, t + 1))
                if x < instance.grid_dims[0] - 1:
                    transitions.append(ground(x + 1, y, a, t + 1))
                if y < instance.grid_dims[1] - 1:
                    transitions.append(ground(x, y + 1, a, t + 1))
                clauses.append(transitions)

    # agent collision
    for x, y in grid:
        for a in range(instance.agent_count):
            for b in range(a + 1, instance.agent_count):
                for t in range(instance.step_count + 1):
                    clauses.append([-ground(x, y, a, t), -ground(x, y, b, t)])

    # illegal swap
    for x1, y1 in grid:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x2, y2 = x1 + dx, y1 + dy
            if (0 > x2 or x2 >= instance.grid_dims[0]) or (
                0 > y2 or y2 >= instance.grid_dims[1]
            ):
                continue

            for a in range(instance.agent_count):
                for b in range(a + 1, instance.agent_count):
                    for t in range(instance.step_count):
                        clauses.append(
                            [
                                -ground(x1, y1, a, t),
                                -ground(x2, y2, a, t + 1),
                                -ground(x2, y2, b, t),
                                -ground(x1, y1, b, t + 1),
                            ]
                        )

    return (
        clauses,
        ground(
            instance.grid_dims[0] - 1,
            instance.grid_dims[1] - 1,
            instance.agent_count - 1,
            instance.step_count,
        ),
        deground,
    )


def call_solver(
    cnf: list[list[int]],
    nr_vars: int,
    output_name: str,
    solver_name: str,
    verbosity: int,
) -> tuple[bytes, bool]:
    with open(output_name, "w") as file:
        file.write("p cnf " + str(nr_vars) + " " + str(len(cnf)) + "\n")
        for clause in cnf:
            file.write(" ".join(str(lit) for lit in clause) + " 0\n")

    stdout = subprocess.run(
        ["./" + solver_name, "-model", "-verb=" + str(verbosity), output_name],
        stdout=subprocess.PIPE,
    ).stdout
    return (stdout, b" SATISFIABLE\n" in stdout)


def print_result(
    stdout: bytes, instance: Instance, deground: dict[int, tuple[int, int, int, int]]
) -> None:
    for line in stdout.decode("utf-8").split("\n"):
        print(
            line
        )  # print the whole output of the SAT solver to stdout, so you can see the raw output for yourself

    print("""
    ######################################################################################
    ###########[ Human readable result of the multi-agent pathfinding problem ]###########
    ######################################################################################
    """)

    model = []
    for line in stdout.decode("utf-8").split("\n"):
        if line.startswith("v "):
            for token in line.split()[1:-1]:
                val = int(token)
                if val > 0:
                    model.append(val)

    paths = [
        [(-1, -1)] * (instance.step_count + 1) for _ in range(instance.agent_count)
    ]

    for var_id in model:
        if var_id in deground:
            x, y, a, t = deground[var_id]
            paths[a][t] = (x, y)

    print(f"Makespan optimum: {instance.step_count}")
    for a, path in enumerate(paths):
        coords = " -> ".join(f"({x},{y})" for x, y in path)
        print(f"Agent {a}: {coords}")


def get_time_bounds(instance: Instance):
    """
    lower: largest manhattan distance between agent start and target
    upper: optiized, naive would be KMN
    """
    lower = max(
        [
            abs(sx - tx) + abs(sy - ty)
            for ((sx, sy), (tx, ty)) in zip(instance.starts, instance.targets)
        ]
    )
    m, n = instance.grid_dims
    upper = 4 * max(m, n) + 8 * min(m, n)
    # the upper bound is from https://arxiv.org/html/2408.05385v1
    # no other parts of the paper except for the upper bound were used

    return (lower, upper)


def main():
    parser = argparse.ArgumentParser(description="mapf")
    parser.add_argument(
        "-i",
        "--input",
        default="input.in",
        type=str,
        help=("The instance file."),
    )
    parser.add_argument(
        "-o",
        "--output",
        default="formula.cnf",
        type=str,
        help=("Output file for the DIMACS format (i.e. the CNF formula)."),
    )
    parser.add_argument(
        "-s",
        "--solver",
        default="glucose",
        type=str,
        help=("The SAT solver to be used."),
    )
    parser.add_argument(
        "-v",
        "--verb",
        default=1,
        type=int,
        choices=range(0, 2),
        help=("Verbosity of the SAT solver used."),
    )

    args = parser.parse_args()
    instance = load_instance(args.input)
    lower_t, upper_t = get_time_bounds(instance)

    is_sat = False
    for t in range(lower_t, upper_t + 1):
        instance.step_count = t
        cnf, nr_vars, deground = encode(instance)
        result, is_sat = call_solver(cnf, nr_vars, args.output, args.solver, args.verb)

        if is_sat:
            print("SATISFIABLE\n\n")
            print_result(result, instance, deground)
            break

    if not is_sat:
        print("UNSATISFIABLE\n\n")


if __name__ == "__main__":
    main()
