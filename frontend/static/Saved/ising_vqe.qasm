// Transverse-field Ising model (2 spins) — variational demo.
// Hamiltonian suggestion: Z0Z1 + 0.5*X0 + 0.5*X1  →  [{"pauli":"ZZ","coeff":1.0},{"pauli":"XI","coeff":0.5},{"pauli":"IX","coeff":0.5}]
OPENQASM 3;
include "stdgates.inc";

input float[64] theta;

qubit[2] q;
bit[2] c;

ry(theta) q[0];
ry(theta) q[1];
cx q[0], q[1];
rx(theta) q[0];
rx(theta) q[1];

measure q -> c;
