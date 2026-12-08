"""Layer-by-layer circuit debugger for OpenQASM and Quanta-derived circuits."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, partial_trace

from compiler.limits import enforce_circuit_limits
from compiler.stats_utils import concurrence_two_qubit, entanglement_entropy
from utils.errors import SimulationError


def _strip_measurements(circuit: QuantumCircuit) -> QuantumCircuit:
    clean = QuantumCircuit(circuit.num_qubits)
    for inst in circuit.data:
        if inst.operation.name in ("measure",):
            continue
        qubits = [clean.qubits[circuit.find_bit(q).index] for q in inst.qubits]
        clean.append(inst.operation, qubits)
    return clean


def _bloch_vector(rho_1q: np.ndarray) -> Dict[str, float]:
    # ρ = (I + x X + y Y + z Z) / 2
    x = float(np.real(np.trace(rho_1q @ np.array([[0, 1], [1, 0]], dtype=complex))))
    y = float(np.real(np.trace(rho_1q @ np.array([[0, -1j], [1j, 0]], dtype=complex))))
    z = float(np.real(np.trace(rho_1q @ np.array([[1, 0], [0, -1]], dtype=complex))))
    return {"x": x, "y": y, "z": z}


def _qsphere_points(statevector) -> List[Dict[str, Any]]:
    psi = np.asarray(statevector, dtype=complex).reshape(-1)
    n = int(round(np.log2(psi.size)))
    points = []
    for i, amp in enumerate(psi):
        mag = float(abs(amp))
        if mag < 1e-10:
            continue
        # Hamming weight → latitude; bitstring → azimuth (simple mapping)
        weight = bin(i).count("1")
        theta = np.pi * weight / max(n, 1)  # 0 → north pole
        phi = 2 * np.pi * i / max(psi.size, 1)
        points.append(
            {
                "index": i,
                "bitstring": format(i, f"0{n}b"),
                "amplitude_real": float(np.real(amp)),
                "amplitude_imag": float(np.imag(amp)),
                "probability": mag * mag,
                "phase": float(np.angle(amp)),
                "theta": float(theta),
                "phi": float(phi),
            }
        )
    return points


def circuit_layers(circuit: QuantumCircuit) -> List[List[Dict[str, Any]]]:
    """Group instructions into depth layers (excluding final measurements grouping loosely)."""
    layers: List[List[Dict[str, Any]]] = []
    # Use Qiskit's depth scheduling via leftmost placement
    # Fall back to one-instruction-per-layer for clarity in the debugger.
    for idx, inst in enumerate(circuit.data):
        op = inst.operation
        qubits = [circuit.find_bit(q).index for q in inst.qubits]
        layers.append(
            [
                {
                    "index": idx,
                    "name": op.name,
                    "qubits": qubits,
                    "params": [float(p) if isinstance(p, (int, float)) else str(p) for p in getattr(op, "params", [])],
                }
            ]
        )
    return layers


def debug_step_circuit(
    code: str,
    *,
    language: str = "openqasm3",
    step: Optional[int] = None,
    parameters: Optional[dict] = None,
) -> Dict[str, Any]:
    from compiler.parser import parse_qasm
    from compiler.variational import bind_parameters

    circuit = parse_qasm(code, language=language)
    if circuit is None:
        raise SimulationError("Parser unavailable")
    if circuit.parameters:
        circuit = bind_parameters(circuit, parameters or {}, require_all=True)
    enforce_circuit_limits(circuit)

    clean = _strip_measurements(circuit)
    layers = circuit_layers(clean)
    total_steps = len(layers)  # after each gate; step 0 = |0...0⟩
    # Allow step in [0, total_steps]
    if step is None:
        step = total_steps
    step = max(0, min(int(step), total_steps))

    prefix = QuantumCircuit(clean.num_qubits)
    for i in range(step):
        for gate_info in layers[i]:
            inst = clean.data[gate_info["index"]]
            prefix.append(inst.operation, [prefix.qubits[q] for q in gate_info["qubits"]])

    if prefix.data:
        sv = Statevector.from_instruction(prefix)
    else:
        sv = Statevector.from_label("0" * clean.num_qubits)

    dens = DensityMatrix(sv)
    amplitudes = [
        {"index": i, "re": float(np.real(a)), "im": float(np.imag(a)), "p": float(abs(a) ** 2)}
        for i, a in enumerate(sv.data)
        if abs(a) > 1e-12
    ]

    bloch = []
    for q in range(clean.num_qubits):
        traced = list(range(clean.num_qubits))
        traced.remove(q)
        rho_q = partial_trace(dens, traced).data
        bloch.append({"qubit": q, **_bloch_vector(np.asarray(rho_q))})

    metrics: Dict[str, Any] = {}
    try:
        metrics["entanglement_entropy_q0"] = entanglement_entropy(sv.data, [0])
    except Exception:
        pass
    if clean.num_qubits == 2:
        try:
            metrics["concurrence"] = concurrence_two_qubit(sv.data)
        except Exception:
            pass
    elif clean.num_qubits > 2:
        try:
            # bipartition qubit 0 vs rest already covered; also 0-1 reduced concurrence if possible
            rho01 = partial_trace(dens, list(range(2, clean.num_qubits)))
            # Pure-state concurrence only — skip mixed reduced states
            if abs(np.trace(rho01.data @ rho01.data) - 1) < 1e-8:
                evals, evecs = np.linalg.eigh(rho01.data)
                psi = evecs[:, -1] * np.sqrt(max(evals[-1], 0))
                metrics["concurrence_01"] = concurrence_two_qubit(psi)
        except Exception:
            pass

    dm = dens.data
    # Truncate density matrix for JSON if large
    dm_out = None
    if clean.num_qubits <= 4:
        dm_out = {
            "real": np.real(dm).tolist(),
            "imag": np.imag(dm).tolist(),
        }

    return {
        "step": step,
        "total_steps": total_steps,
        "layers": layers,
        "num_qubits": clean.num_qubits,
        "statevector": amplitudes,
        "bloch": bloch,
        "qsphere": _qsphere_points(sv.data),
        "density_matrix": dm_out,
        "metrics": metrics,
        "label": "initial" if step == 0 else layers[step - 1][0]["name"],
    }
