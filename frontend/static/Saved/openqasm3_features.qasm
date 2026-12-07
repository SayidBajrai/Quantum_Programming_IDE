// OpenQASM 3 showcase — parameters, aliases, gate modifiers, control flow
OPENQASM 3.0;
include "stdgates.inc";

// "angle" is a reserved type keyword in OpenQASM 3, so use "theta".
input float[64] theta;

qubit[3] q;
bit[2] mid;
bit[3] out;

let aliased = q[0:1];

// "ctrl" is a reserved gate-modifier keyword, so name the arguments control/target.
gate my_gate(a) control, target {
  gphase(a / 2);
  ry(a) control;
  cx control, target;
}

// gphase takes no qubits; ctrl @ makes a one-qubit controlled phase gate.
// This is equivalent to p(-a) on the qubit.
gate my_phase(a) target {
  ctrl @ inv @ gphase(a) target;
}

my_gate(theta * 2) aliased[0], q[{1, 2}][0];
measure q[0] -> mid[0];
measure q[1] -> mid[1];

while (mid == "00") {
  reset q[0];
  reset q[1];
  my_gate(theta) q[0], q[1];
  my_phase(theta - pi / 2) q[1];
  mid[0] = measure q[0];
  mid[1] = measure q[1];
}

if (mid[0]) {
  let inner_alias = q[{0, 1}];
  reset inner_alias;
}

out = measure q;
