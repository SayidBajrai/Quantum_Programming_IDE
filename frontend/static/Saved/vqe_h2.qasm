// VQE ansatz for a minimal H2-inspired Hamiltonian demo.
// Free parameter: theta. Optimize ⟨H⟩ with Quantum Lab → Expectation / Optimize.
// Suggested Hamiltonian (Pauli list): [{"pauli":"II","coeff":-1.052},{"pauli":"ZI","coeff":0.398},{"pauli":"IZ","coeff":-0.398},{"pauli":"ZZ","coeff":-0.011},{"pauli":"XX","coeff":0.181}]
OPENQASM 3;
include "stdgates.inc";

input float[64] theta;

qubit[2] q;
bit[2] c;

// Hardware-efficient ansatz
ry(theta) q[0];
ry(theta) q[1];
cx q[0], q[1];
ry(theta) q[0];
ry(theta) q[1];

measure q -> c;
