# Description of the Implemented Verification Solution

## 1. Problem statement

In this work, the problem of **verification of Peterson’s mutual exclusion algorithm** is considered.

The main goal is to check the following property:

- **Mutual exclusion** - two processes must never be in the critical section at the same time.

Additionally, the implementation also checks:

- **Deadlock freedom** - the system should not reach a state where no further actions are possible.

To better demonstrate how the verification works, two additional protocols are included:

- a naïve flag protocol, which leads to deadlock,
- a broken protocol, which violates mutual exclusion.

These examples help show that the implemented checker can both confirm correctness and detect errors.

---

## 2. Formalization of the problem

The problem is formalized using an **explicit-state transition system**, implemented in Python.

### State representation

Each system state is defined as a tuple consisting of:

- `pc0`, `pc1` - program counters of both processes,
- `flag0`, `flag1` - Boolean variables indicating whether a process wants to enter the critical section,
- `turn` - a shared variable used to resolve conflicts.

Each process is modeled as a sequence of steps:

1. set its flag,
2. assign turn to the other process,
3. wait until it is allowed to enter,
4. enter the critical section,
5. reset its flag.

---

### Transition relation

A transition represents one step executed by one process.

The waiting condition in Peterson’s algorithm is modeled as:

    (not flag[j]) or (turn == i)

This means that a process can enter the critical section only if:

- the other process is not interested,  
- or it is its turn.

---

### Property definition

The safety property is defined as:

    not (CS0 and CS1)

This means both processes cannot be in the critical section simultaneously.

The verification is done by:

- exploring all reachable states,
- checking the property in each state,
- generating a counterexample if a violation is found.

Deadlock is detected by checking whether a state has no outgoing transitions.

---

## 3. Motivation for chosen approach

This approach was chosen for several reasons.

First, Peterson’s algorithm can be modeled as a finite-state system, which makes it suitable for exhaustive verification.

Second, explicit-state model checking is easy to understand and implement, especially for educational purposes.

Third, it allows generating clear counterexamples, which helps to understand why an algorithm fails.

---

### Alternative approaches

Several alternative approaches exist.

Theorem proving tools such as Coq or Lean provide strong formal guarantees, but require manual proof construction and are more complex.

SMT solvers can scale better to larger problems, but they are less transparent and harder to interpret.

---

## 4. Steps of the solution

### Step 1: State definition

A state structure is defined with all relevant variables.

This is necessary to precisely describe the system.

---

### Step 2: Transition definition

A `successors` function defines all possible next states.

This models how the system evolves.

---

### Step 3: Initial states

The algorithm starts with both possible values of `turn`.

This avoids bias towards a specific initial configuration.

---

### Step 4: State exploration

Breadth-first search (BFS) is used to explore all reachable states.

This ensures full coverage of the system behavior.

---

### Step 5: Invariant checking

Each visited state is checked for violation of mutual exclusion.

If a violation is found, execution stops and a trace is produced.

---

### Step 6: Trace reconstruction

The algorithm stores parent states to reconstruct execution paths.

This helps to understand how an error occurs.

---

### Step 7: Deadlock detection

States without outgoing transitions are identified as deadlocks.

---

### Step 8: Comparison protocols

Additional incorrect algorithms are tested.

This demonstrates that the checker can detect different types of issues.

---

## 5. Results

After running the program:

- Peterson’s algorithm:
  - mutual exclusion holds,
  - no deadlocks are found.

- Naïve flag protocol:
  - mutual exclusion holds,
  - deadlocks are detected.

- Broken protocol:
  - mutual exclusion is violated,
  - a counterexample trace is generated.

---

## 6. Possible extensions

The same approach can be applied to:

- other synchronization algorithms (Dekker, Bakery),
- distributed protocols,
- producer-consumer problems,
- simple AI planning tasks.

The general method remains the same:

1. define states,
2. define transitions,
3. explore all possibilities,
4. verify properties.

---

## 7. How to run

Run the following command:

    python model_check.py

or:

    python verify.py

The first command shows detailed output,  
the second checks correctness automatically.
