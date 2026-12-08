// Teleportation with mid-circuit measurement + classical feed-forward.
// Aer executes the `if` corrections dynamically (dynamic circuits).
OPENQASM 3;
include "stdgates.inc";

qubit[3] q;
bit[3] c;

// Prepare |ψ⟩ on Alice's qubit
ry(pi / 3) q[0];

// Shared Bell pair
h q[1];
cx q[1], q[2];

// Bell measurement
cx q[0], q[1];
h q[0];
measure q[0] -> c[0];
measure q[1] -> c[1];

// Feed-forward corrections on Bob's qubit
if (c[1]) x q[2];
if (c[0]) z q[2];

measure q[2] -> c[2];
