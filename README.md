# Explicit-State Verification of Peterson's Mutual Exclusion Algorithm

This project implements a simple model checker in Python and uses it to verify a classic problem from program verification: **mutual exclusion for two concurrent processes**.

---

## What is included

The project contains the following files:

- `model_check.py` - implementation of the model checker and system models  
- `verify.py` - a script that checks expected results automatically  
- `run_output.txt` - example output of the program  
- `DESCRIPTION.md` - detailed explanation of the problem and solution  

---

## Problem solved

The main goal of the project is to verify **Peterson’s algorithm** for two processes.

The checker proves correctness using exhaustive exploration of all reachable states in the model.

The following properties are verified:

- **Mutual exclusion** - both processes are never in the critical section at the same time  
- **Deadlock freedom** - the system does not reach a state where no actions are possible  

To demonstrate correctness and error detection, two additional protocols are also included:

- `naive_flags` - a simple protocol using only flags, which leads to deadlock  
- `racey_no_wait` - a broken protocol that violates mutual exclusion  

---

## How to reproduce the results

### Requirements

- Python 3.10 or higher  
- no external libraries are required  

---

### Run all checks

```bash
python model_check.py
```

---

### Run a specific algorithm

```bash
python model_check.py --algorithm peterson
python model_check.py --algorithm naive_flags
python model_check.py --algorithm racey_no_wait
```

---

### Run verification script

```bash
python verify.py
```

---

### Expected results

- Peterson:
  - mutual exclusion holds  
  - no deadlocks  

- Naïve flags:
  - mutual exclusion holds  
  - deadlocks are detected  

- Racey protocol:
  - mutual exclusion is violated  
  - a counterexample trace is produced  

---

## Modeling approach

The system is modeled as a finite-state transition system.

Each state consists of:

- `pc0`, `pc1` - current positions of processes  
- `flag0`, `flag1` - whether a process wants to enter  
- `turn` - shared variable used to resolve conflicts  

The checker explores all states using **breadth-first search (BFS)** starting from both possible initial values of `turn`.

---

## Property being verified

The main safety condition is:

```
not (CS0 and CS1)
```

This means that both processes cannot be in the critical section at the same time.

In temporal logic, this corresponds to:

```
AG not (CS0 and CS1)
```

---

## Why this is a valid verification

The system is finite-state, so all possible executions can be explored.

The checker examines every reachable state:

- if no violation is found → the property holds  
- if a violation exists → a counterexample trace is generated  

This approach replaces manual proof with exhaustive verification.

---

## Notes

This implementation verifies a simplified model of Peterson’s algorithm, not real machine-level execution.

This is intentional, as the goal of the project is to demonstrate:

- clear formalization  
- reproducible verification  
- understandable results  

---

## Additional note

Model checking explores all possible executions, unlike testing which covers only selected cases.
