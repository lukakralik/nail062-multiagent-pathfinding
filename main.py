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
    step_count: int
    grid_dims: tuple[int, int]


def load_instance(input_file_name: str) -> Instance:
    starts = []
    targets = []
    with open(input_file_name, "r") as file:
        m, n = map(int, file.readline().split())
        k = int(file.readline())
        t = int(file.readline())
        for _ in range(k):
            sx, sy, tx, ty = map(int, file.readline().split())
            starts.append((sx, sy))
            targets.append((tx, ty))

    return Instance(
        agent_count=k, starts=starts, targets=targets, step_count=t, grid_dims=(m, n)
    )


def encode(instance: Instance) -> tuple[Any, Any]:
    pass


def call_solver(cnf, nr_vars, output_name, solver_name, verbosity):
    with open(output_name, "w") as file:
        file.write("p cnf " + str(nr_vars) + " " + str(len(cnf)) + "\n")
        for clause in cnf:
            file.write(" ".join(str(lit) for lit in clause) + "\n")

    return subprocess.run(
        ["./" + solver_name, "-model", "-verb=" + str(verbosity), output_name],
        stdout=subprocess.PIPE,
    )


def print_result(result: Any) -> str:
    pass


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
    cnf, nr_vars = encode(instance)
    result = call_solver(cnf, nr_vars, args.output, args.solver, args.verb)
    print_result(result)


if __name__ == "__main__":
    main()
