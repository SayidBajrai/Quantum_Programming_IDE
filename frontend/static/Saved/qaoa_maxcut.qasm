// QAOA p=1 for MaxCut on a triangle (3 vertices, edges 0-1, 1-2, 0-2).
// Parameters: gamma (problem), beta (mixer).
// Cost Hamiltonian ≈ 0.5*(II + ZZ) terms per edge — use sweep/optimize in Quantum Lab.
OPENQASM 3;
include "stdgates.inc";

input float[64] gamma;
input float[64] beta;

qubit[3] q;
bit[3] c;

// Initial |+⟩^n
h q[0];
h q[1];
h q[2];

// Cost unitary e^{-i gamma Z_i Z_j} ≈ RZZ(2*gamma)
rzz(2 * gamma) q[0], q[1];
rzz(2 * gamma) q[1], q[2];
rzz(2 * gamma) q[0], q[2];

// Mixer e^{-i beta X}
rx(2 * beta) q[0];
rx(2 * beta) q[1];
rx(2 * beta) q[2];

measure q -> c;
