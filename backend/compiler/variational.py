"""Parameter binding, expectation values, sweeps, and simple optimizers."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Pauli, SparsePauliOp, Statevector

from compiler.limits import enforce_circuit_limits
from compiler.simulator import simulate
from utils.errors import SimulationError


def list_parameters(circuit: QuantumCircuit) -> List[str]:
    return [str(p.name) if hasattr(p, "name") else str(p) for p in circuit.parameters]


def bind_parameters(
    circuit: QuantumCircuit,
    values: Optional[Mapping[str, float]] = None,
    *,
    require_all: bool = True,
) -> QuantumCircuit:
    """Bind free parameters. Do not silently default unbound ones to π/2."""
    if not circuit.parameters:
        return circuit
    values = values or {}
    binds = {}
    missing = []
    for param in circuit.parameters:
        key = str(param.name) if hasattr(param, "name") else str(param)
        if key in values:
            binds[param] = float(values[key])
        elif str(param) in values:
            binds[param] = float(values[str(param)])
        else:
            missing.append(key)
    if missing and require_all:
        raise SimulationError(
            "Unbound parameters: "
            + ", ".join(missing)
            + ". Set them in the parameter panel or pass `parameters` in the request."
        )
    if not binds:
        return circuit
    return circuit.assign_parameters(binds)


def _normalize_pauli(op: str, n_qubits: int) -> str:
    s = op.strip().upper().replace(" ", "")
    if len(s) == n_qubits and all(c in "IXYZ" for c in s):
        return s
    # Accept sparse forms like "Z0" or "X0Y1"
    labels = ["I"] * n_qubits
    i = 0
    while i < len(s):
        if s[i] not in "IXYZ":
            raise SimulationError(f"Invalid Pauli token in '{op}'")
        pauli = s[i]
        i += 1
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1
        if j == i:
            raise SimulationError(f"Pauli '{op}' needs qubit indices (e.g. Z0 or X0Y1)")
        q = int(s[i:j])
        if q < 0 or q >= n_qubits:
            raise SimulationError(f"Qubit index {q} out of range for {n_qubits}-qubit circuit")
        # Qiskit Pauli string is little-endian (rightmost = qubit 0)
        labels[n_qubits - 1 - q] = pauli
        i = j
    return "".join(labels)


def parse_hamiltonian(spec: Any, n_qubits: int) -> SparsePauliOp:
    """Parse Hamiltonian from string list or [{pauli, coeff}, ...] JSON."""
    if isinstance(spec, SparsePauliOp):
        return spec
    if isinstance(spec, str):
        # "1.0 * Z0 + 0.5 * X0X1" style
        terms = []
        for part in spec.replace("-", "+-").split("+"):
            part = part.strip()
            if not part:
                continue
            if "*" in part:
                coeff_s, pauli_s = part.split("*", 1)
                coeff = float(coeff_s.strip())
                pauli = _normalize_pauli(pauli_s.strip(), n_qubits)
            else:
                coeff = 1.0
                pauli = _normalize_pauli(part, n_qubits)
            terms.append((pauli, coeff))
        return SparsePauliOp.from_list(terms)
    if isinstance(spec, (list, tuple)):
        terms = []
        for item in spec:
            if isinstance(item, str):
                terms.append((_normalize_pauli(item, n_qubits), 1.0))
            elif isinstance(item, dict):
                pauli = _normalize_pauli(str(item.get("pauli") or item.get("op")), n_qubits)
                coeff = float(item.get("coeff", item.get("coefficient", 1.0)))
                terms.append((pauli, coeff))
            elif isinstance(item, (list, tuple)) and len(item) == 2:
                terms.append((_normalize_pauli(str(item[0]), n_qubits), float(item[1])))
            else:
                raise SimulationError(f"Unsupported Hamiltonian term: {item}")
        return SparsePauliOp.from_list(terms)
    raise SimulationError("Hamiltonian must be a string, list of terms, or SparsePauliOp")


def expectation_statevector(circuit: QuantumCircuit, hamiltonian: Any) -> float:
    circ = circuit.remove_final_measurements(inplace=False) if hasattr(circuit, "remove_final_measurements") else circuit.copy()
    # Strip measurements for statevector expectation
    clean = QuantumCircuit(circ.num_qubits)
    for inst in circ.data:
        if inst.operation.name in ("measure", "barrier", "reset"):
            continue
        clean.append(inst.operation, inst.qubits, inst.clbits)
    op = parse_hamiltonian(hamiltonian, clean.num_qubits)
    sv = Statevector.from_instruction(clean)
    return float(np.real(sv.expectation_value(op)))


def expectation_shots(
    circuit: QuantumCircuit,
    hamiltonian: Any,
    *,
    shots: int = 1024,
    seed: Optional[int] = None,
    method: str = "automatic",
    optimization_level: int = 1,
    noise_level: float = 0.0,
    noise_options: Optional[dict] = None,
) -> Dict[str, Any]:
    """Estimate ⟨H⟩ from Pauli measurements (diagonalized per term)."""
    op = parse_hamiltonian(hamiltonian, circuit.num_qubits)
    total = 0.0
    term_results = []
    variance_acc = 0.0
    for pauli, coeff in zip(op.paulis, op.coeffs):
        label = pauli.to_label()
        meas_circ = _pauli_measure_circuit(circuit, label)
        counts = simulate(
            meas_circ,
            shots=shots,
            seed=seed,
            method=method,
            optimization_level=optimization_level,
            noise_level=noise_level,
            noise_options=noise_options or {},
            parameter_values=None,
            allow_unbound=False,
        )
        exp_p, var_p = _pauli_exp_from_counts(counts, label, shots)
        contrib = float(np.real(coeff) * exp_p)
        total += contrib
        variance_acc += (abs(float(coeff)) ** 2) * var_p / max(shots, 1)
        term_results.append(
            {
                "pauli": label,
                "coeff": float(np.real(coeff)),
                "expectation": float(exp_p),
                "contribution": contrib,
            }
        )
    stderr = math.sqrt(max(variance_acc, 0.0))
    return {
        "expectation": total,
        "stderr": stderr,
        "ci_low": total - 1.96 * stderr,
        "ci_high": total + 1.96 * stderr,
        "terms": term_results,
        "shots": shots,
    }


def _pauli_measure_circuit(circuit: QuantumCircuit, pauli_label: str) -> QuantumCircuit:
    base = QuantumCircuit(circuit.num_qubits, circuit.num_qubits)
    for inst in circuit.data:
        if inst.operation.name in ("measure", "barrier"):
            continue
        base.append(inst.operation, [base.qubits[circuit.find_bit(q).index] for q in inst.qubits])
    # Pauli string is little-endian: rightmost char = qubit 0
    for q, p in enumerate(reversed(pauli_label)):
        if p == "X":
            base.h(q)
        elif p == "Y":
            base.sdg(q)
            base.h(q)
        elif p == "I":
            continue
        # Z: computational basis
        if p != "I":
            base.measure(q, q)
        else:
            # Still measure unused qubits as 0 contribution via skipping — measure all for Aer simplicity
            base.measure(q, q)
    # Ensure every qubit measured once
    measured = {inst.clbits[0] for inst in base.data if inst.operation.name == "measure"}
    for q in range(base.num_qubits):
        if base.clbits[q] not in measured:
            base.measure(q, q)
    return base


def _pauli_exp_from_counts(counts: Mapping[str, int], pauli_label: str, shots: int) -> Tuple[float, float]:
    """Compute ⟨P⟩ and sample variance for a computational-basis Pauli measurement."""
    active = [i for i, p in enumerate(reversed(pauli_label)) if p != "I"]
    if not active:
        return 1.0, 0.0
    exp = 0.0
    for bitstring, count in counts.items():
        bits = bitstring.replace(" ", "")
        # Qiskit bitstrings are little-endian (rightmost = qubit 0)
        parity = 0
        for q in active:
            idx = len(bits) - 1 - q
            if 0 <= idx < len(bits) and bits[idx] == "1":
                parity ^= 1
        eigenvalue = -1.0 if parity else 1.0
        exp += eigenvalue * count
    exp /= max(shots, 1)
    # For ±1 observables, Var = 1 - ⟨P⟩²
    var = max(0.0, 1.0 - exp * exp)
    return float(exp), float(var)


def parameter_sweep(
    circuit: QuantumCircuit,
    param_name: str,
    values: Sequence[float],
    *,
    fixed: Optional[Mapping[str, float]] = None,
    hamiltonian: Any = None,
    shots: int = 1024,
    seed: Optional[int] = None,
    method: str = "automatic",
    optimization_level: int = 1,
    noise_level: float = 0.0,
    noise_options: Optional[dict] = None,
    outcome: Optional[str] = None,
) -> Dict[str, Any]:
    """Sweep one parameter; return ⟨H⟩ or P(outcome) vs θ."""
    points = []
    for v in values:
        binds = dict(fixed or {})
        binds[param_name] = float(v)
        bound = bind_parameters(circuit, binds, require_all=True)
        enforce_circuit_limits(bound)
        if hamiltonian is not None:
            exact = expectation_statevector(bound, hamiltonian)
            shot_est = expectation_shots(
                bound,
                hamiltonian,
                shots=shots,
                seed=seed,
                method=method,
                optimization_level=optimization_level,
                noise_level=noise_level,
                noise_options=noise_options,
            )
            points.append(
                {
                    "value": float(v),
                    "expectation_exact": exact,
                    "expectation": shot_est["expectation"],
                    "stderr": shot_est["stderr"],
                    "ci_low": shot_est["ci_low"],
                    "ci_high": shot_est["ci_high"],
                }
            )
        else:
            counts = simulate(
                bound,
                shots=shots,
                seed=seed,
                method=method,
                optimization_level=optimization_level,
                noise_level=noise_level,
                noise_options=noise_options or {},
            )
            if outcome is None:
                # Most probable outcome probability
                top = max(counts.items(), key=lambda kv: kv[1])[0] if counts else "0"
                prob = counts.get(top, 0) / max(shots, 1)
                points.append({"value": float(v), "probability": prob, "outcome": top, "counts": counts})
            else:
                prob = counts.get(outcome, 0) / max(shots, 1)
                points.append({"value": float(v), "probability": prob, "outcome": outcome, "counts": counts})
    return {"parameter": param_name, "points": points, "hamiltonian": hamiltonian is not None}


def optimize_parameters(
    circuit: QuantumCircuit,
    hamiltonian: Any,
    *,
    initial: Optional[Mapping[str, float]] = None,
    method: str = "COBYLA",
    maxiter: int = 40,
    shots: int = 0,
    seed: Optional[int] = None,
    sim_method: str = "automatic",
    optimization_level: int = 1,
    noise_level: float = 0.0,
    noise_options: Optional[dict] = None,
) -> Dict[str, Any]:
    """Minimize ⟨H⟩ with SciPy COBYLA or a simple SPSA loop."""
    names = list_parameters(circuit)
    if not names:
        raise SimulationError("Circuit has no free parameters to optimize")
    x0 = np.array([float((initial or {}).get(n, math.pi / 2.0)) for n in names], dtype=float)
    history: List[Dict[str, Any]] = []

    def objective(x: np.ndarray) -> float:
        binds = {n: float(v) for n, v in zip(names, x)}
        bound = bind_parameters(circuit, binds, require_all=True)
        if shots and shots > 0:
            est = expectation_shots(
                bound,
                hamiltonian,
                shots=shots,
                seed=seed,
                method=sim_method,
                optimization_level=optimization_level,
                noise_level=noise_level,
                noise_options=noise_options,
            )
            energy = est["expectation"]
            stderr = est["stderr"]
        else:
            energy = expectation_statevector(bound, hamiltonian)
            stderr = 0.0
        history.append({"iteration": len(history), "parameters": binds, "energy": energy, "stderr": stderr})
        return float(energy)

    opt_method = (method or "COBYLA").upper()
    if opt_method == "SPSA":
        x = x0.copy()
        a0, c0 = 0.2, 0.1
        rng = np.random.default_rng(seed)
        best_e = objective(x)
        best_x = x.copy()
        for k in range(1, maxiter + 1):
            ak = a0 / ((k + 10) ** 0.602)
            ck = c0 / (k ** 0.101)
            delta = rng.choice([-1.0, 1.0], size=len(x))
            e_plus = objective(x + ck * delta)
            e_minus = objective(x - ck * delta)
            ghat = (e_plus - e_minus) / (2.0 * ck * delta)
            x = x - ak * ghat
            e = objective(x)
            if e < best_e:
                best_e = e
                best_x = x.copy()
        result_x = best_x
        result_e = best_e
    else:
        try:
            from scipy.optimize import minimize
        except ImportError as exc:
            raise SimulationError("SciPy is required for COBYLA. pip install scipy") from exc
        res = minimize(objective, x0, method="COBYLA", options={"maxiter": maxiter, "rhobeg": 0.5})
        result_x = np.asarray(res.x, dtype=float)
        result_e = float(res.fun)

    binds = {n: float(v) for n, v in zip(names, result_x)}
    return {
        "method": opt_method,
        "parameters": binds,
        "energy": float(result_e),
        "history": history,
        "iterations": len(history),
    }


def run_variational_job(
    code: str,
    *,
    language: str = "openqasm3",
    action: str = "expect",
    parameters: Optional[Mapping[str, float]] = None,
    hamiltonian: Any = None,
    sweep: Optional[dict] = None,
    optimize: Optional[dict] = None,
    shots: int = 1024,
    seed: Optional[int] = None,
    method: str = "automatic",
    optimization_level: int = 1,
    noise_level: float = 0.0,
    noise_options: Optional[dict] = None,
) -> Dict[str, Any]:
    from compiler.parser import parse_qasm

    circuit = parse_qasm(code, language=language)
    if circuit is None:
        raise SimulationError("Parser unavailable")
    enforce_circuit_limits(circuit)
    params = list_parameters(circuit)
    action = (action or "expect").lower()

    if action == "list_parameters":
        return {"parameters": params}

    if action == "sweep":
        if not sweep:
            raise SimulationError("sweep config required")
        name = sweep.get("parameter") or (params[0] if params else None)
        if not name:
            raise SimulationError("No parameter to sweep")
        start = float(sweep.get("start", 0.0))
        stop = float(sweep.get("stop", 2 * math.pi))
        steps = max(2, min(64, int(sweep.get("steps", 17))))
        values = list(np.linspace(start, stop, steps))
        fixed = dict(parameters or {})
        fixed.pop(name, None)
        return parameter_sweep(
            circuit,
            name,
            values,
            fixed=fixed,
            hamiltonian=hamiltonian or sweep.get("hamiltonian"),
            shots=shots,
            seed=seed,
            method=method,
            optimization_level=optimization_level,
            noise_level=noise_level,
            noise_options=noise_options,
            outcome=sweep.get("outcome"),
        )

    if action == "optimize":
        if hamiltonian is None and optimize:
            hamiltonian = optimize.get("hamiltonian")
        if hamiltonian is None:
            raise SimulationError("Hamiltonian required for optimize")
        opt_cfg = optimize or {}
        return optimize_parameters(
            circuit,
            hamiltonian,
            initial=parameters,
            method=opt_cfg.get("method", "COBYLA"),
            maxiter=int(opt_cfg.get("maxiter", 40)),
            shots=int(opt_cfg.get("shots", 0)),
            seed=seed,
            sim_method=method,
            optimization_level=optimization_level,
            noise_level=noise_level,
            noise_options=noise_options,
        )

    # default: expect
    if hamiltonian is None:
        raise SimulationError("Hamiltonian required for expectation")
    bound = bind_parameters(circuit, parameters, require_all=True)
    exact = expectation_statevector(bound, hamiltonian)
    shot_est = expectation_shots(
        bound,
        hamiltonian,
        shots=shots,
        seed=seed,
        method=method,
        optimization_level=optimization_level,
        noise_level=noise_level,
        noise_options=noise_options,
    )
    return {
        "parameters": parameters or {},
        "expectation_exact": exact,
        "expectation": shot_est["expectation"],
        "stderr": shot_est["stderr"],
        "ci_low": shot_est["ci_low"],
        "ci_high": shot_est["ci_high"],
        "terms": shot_est["terms"],
        "free_parameters": params,
    }
