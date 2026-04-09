from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class State:
    pc0: int
    pc1: int
    flag0: bool
    flag1: bool
    turn: int

    def pc(self, proc: int) -> int:
        return self.pc0 if proc == 0 else self.pc1

    def flag(self, proc: int) -> bool:
        return self.flag0 if proc == 0 else self.flag1

    def replace(self, *, pc0: Optional[int] = None, pc1: Optional[int] = None,
                flag0: Optional[bool] = None, flag1: Optional[bool] = None,
                turn: Optional[int] = None) -> "State":
        return State(
            self.pc0 if pc0 is None else pc0,
            self.pc1 if pc1 is None else pc1,
            self.flag0 if flag0 is None else flag0,
            self.flag1 if flag1 is None else flag1,
            self.turn if turn is None else turn,
        )


ALGORITHMS = ("peterson", "naive_flags", "racey_no_wait")

PC_LABELS = {
    "peterson": {
        0: "set_flag",
        1: "set_turn",
        2: "await",
        3: "critical",
        4: "clear_flag",
    },
    "naive_flags": {
        0: "set_flag",
        1: "await_other_false",
        2: "critical",
        3: "clear_flag",
    },
    "racey_no_wait": {
        0: "set_flag",
        1: "critical",
        2: "clear_flag",
    },
}

CRITICAL_PC = {
    "peterson": 3,
    "naive_flags": 2,
    "racey_no_wait": 1,
}


TraceItem = Tuple[State, Optional[str]]
Transition = Tuple[State, str]
ParentMap = Dict[State, Tuple[Optional[State], Optional[str]]]


def initial_states() -> List[State]:
    # Model both possible initial values of the shared turn variable.
    return [
        State(pc0=0, pc1=0, flag0=False, flag1=False, turn=0),
        State(pc0=0, pc1=0, flag0=False, flag1=False, turn=1),
    ]


def in_critical(state: State, proc: int, algorithm: str) -> bool:
    return state.pc(proc) == CRITICAL_PC[algorithm]



def format_state(state: State, algorithm: str) -> str:
    labels = PC_LABELS[algorithm]
    return (
        "State("
        f"P0={labels[state.pc0]}, "
        f"P1={labels[state.pc1]}, "
        f"flag0={state.flag0}, "
        f"flag1={state.flag1}, "
        f"turn={state.turn}"
        ")"
    )



def _set_pc(state: State, proc: int, pc: int) -> State:
    return state.replace(pc0=pc) if proc == 0 else state.replace(pc1=pc)



def _set_flag(state: State, proc: int, value: bool) -> State:
    return state.replace(flag0=value) if proc == 0 else state.replace(flag1=value)



def successors(state: State, algorithm: str) -> List[Transition]:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    result: List[Transition] = []
    for proc in (0, 1):
        other = 1 - proc
        pc = state.pc(proc)
        if algorithm == "peterson":
            if pc == 0:
                next_state = _set_pc(_set_flag(state, proc, True), proc, 1)
                result.append((next_state, f"P{proc}: flag[{proc}] := True"))
            elif pc == 1:
                next_state = _set_pc(state.replace(turn=other), proc, 2)
                result.append((next_state, f"P{proc}: turn := {other}"))
            elif pc == 2:
                guard = (not state.flag(other)) or (state.turn == proc)
                if guard:
                    next_state = _set_pc(state, proc, 3)
                    result.append((next_state, f"P{proc}: await passes"))
            elif pc == 3:
                next_state = _set_pc(state, proc, 4)
                result.append((next_state, f"P{proc}: leave critical"))
            elif pc == 4:
                next_state = _set_pc(_set_flag(state, proc, False), proc, 0)
                result.append((next_state, f"P{proc}: flag[{proc}] := False"))
            else:
                raise AssertionError(f"Bad PC {pc} for Peterson")

        elif algorithm == "naive_flags":
            if pc == 0:
                next_state = _set_pc(_set_flag(state, proc, True), proc, 1)
                result.append((next_state, f"P{proc}: flag[{proc}] := True"))
            elif pc == 1:
                if not state.flag(other):
                    next_state = _set_pc(state, proc, 2)
                    result.append((next_state, f"P{proc}: await passes"))
            elif pc == 2:
                next_state = _set_pc(state, proc, 3)
                result.append((next_state, f"P{proc}: leave critical"))
            elif pc == 3:
                next_state = _set_pc(_set_flag(state, proc, False), proc, 0)
                result.append((next_state, f"P{proc}: flag[{proc}] := False"))
            else:
                raise AssertionError(f"Bad PC {pc} for naive_flags")

        elif algorithm == "racey_no_wait":
            if pc == 0:
                next_state = _set_pc(_set_flag(state, proc, True), proc, 1)
                result.append((next_state, f"P{proc}: flag[{proc}] := True"))
            elif pc == 1:
                next_state = _set_pc(state, proc, 2)
                result.append((next_state, f"P{proc}: leave critical"))
            elif pc == 2:
                next_state = _set_pc(_set_flag(state, proc, False), proc, 0)
                result.append((next_state, f"P{proc}: flag[{proc}] := False"))
            else:
                raise AssertionError(f"Bad PC {pc} for racey_no_wait")

    return result



def reconstruct_trace(target: State, parent: ParentMap) -> List[TraceItem]:
    path: List[TraceItem] = []
    cursor: Optional[State] = target
    while cursor is not None:
        prev, action = parent[cursor]
        path.append((cursor, action))
        cursor = prev
    path.reverse()
    return path



def check_algorithm(algorithm: str) -> dict:
    init = initial_states()
    queue = deque(init)
    parent: ParentMap = {}
    for s in init:
        parent[s] = (None, None)

    reachable: List[State] = []
    safety_violation: Optional[State] = None
    deadlocks: List[State] = []

    while queue:
        state = queue.popleft()
        reachable.append(state)

        if in_critical(state, 0, algorithm) and in_critical(state, 1, algorithm):
            safety_violation = state
            break

        succs = successors(state, algorithm)
        if not succs:
            deadlocks.append(state)

        for next_state, label in succs:
            if next_state not in parent:
                parent[next_state] = (state, label)
                queue.append(next_state)

    result = {
        "algorithm": algorithm,
        "reachable_states": len(parent),
        "exploration_order_states": len(reachable),
        "safety_holds": safety_violation is None,
        "safety_violation": safety_violation,
        "safety_trace": reconstruct_trace(safety_violation, parent) if safety_violation else None,
        "deadlocks": deadlocks,
        "deadlock_trace": reconstruct_trace(deadlocks[0], parent) if deadlocks else None,
        "visited_states": list(parent.keys()),
    }
    return result



def print_trace(trace: Sequence[TraceItem], algorithm: str) -> None:
    if not trace:
        return
    first_state, _ = trace[0]
    print(f"  0. {format_state(first_state, algorithm)}")
    for idx, (state, action) in enumerate(trace[1:], start=1):
        print(f"  {idx}. {action}")
        print(f"     {format_state(state, algorithm)}")



def print_report(result: dict) -> None:
    algorithm = result["algorithm"]
    print(f"=== {algorithm} ===")
    print(f"reachable states: {result['reachable_states']}")
    print(f"mutual exclusion holds: {result['safety_holds']}")
    print(f"deadlocks found: {len(result['deadlocks'])}")

    if not result["safety_holds"]:
        print("counterexample to mutual exclusion:")
        print_trace(result["safety_trace"], algorithm)

    if result["deadlocks"]:
        print("first deadlock trace:")
        print_trace(result["deadlock_trace"], algorithm)
    print()



def main() -> None:
    parser = argparse.ArgumentParser(
        description="Explicit-state model checker for Peterson's algorithm and two comparison algorithms."
    )
    parser.add_argument(
        "--algorithm",
        choices=["all", *ALGORITHMS],
        default="all",
        help="Which algorithm to check.",
    )
    args = parser.parse_args()

    targets = ALGORITHMS if args.algorithm == "all" else (args.algorithm,)
    for alg in targets:
        print_report(check_algorithm(alg))


if __name__ == "__main__":
    main()
