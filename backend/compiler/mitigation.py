"""Readout-error mitigation and zero-noise extrapolation (ZNE)."""
from __future__ import annotations

from typing import Dict, List, Mapping, Optional, Tuple

import numpy as np

from utils.errors import SimulationError


def calibration_matrix(n_qubits: int, readout_error: float) -> np.ndarray:
    """Build a product readout confusion matrix for symmetric bit-flip readout."""
    p = max(0.0, min(0.5, float(readout_error)))
    single = np.array([[1 - p, p], [p, 1 - p]], dtype=float)
    mat = np.array([[1.0]], dtype=float)
    for _ in range(n_qubits):
        mat = np.kron(mat, single)
    return mat


def mitigate_readout_counts(
    counts: Mapping[str, int],
    *,
    n_qubits: Optional[int] = None,
    readout_error: float = 0.0,
    calibration: Optional[np.ndarray] = None,
) -> Dict[str, float]:
    """Apply inverse calibration matrix to counts (quasi-probabilities clipped ≥ 0)."""
    if not counts:
        return {}
    keys = sorted(counts.keys(), key=lambda s: (len(s), s))
    width = n_qubits or max(len(k.replace(" ", "")) for k in keys)
    dim = 2**width
    vec = np.zeros(dim, dtype=float)
    for bitstring, count in counts.items():
        bits = bitstring.replace(" ", "")[-width:].zfill(width)
        idx = int(bits, 2)
        vec[idx] += float(count)
    shots = float(vec.sum()) or 1.0
    probs = vec / shots
    A = calibration if calibration is not None else calibration_matrix(width, readout_error)
    try:
        mitigated = np.linalg.solve(A, probs)
    except np.linalg.LinAlgError:
        mitigated = np.linalg.pinv(A) @ probs
    mitigated = np.clip(mitigated, 0.0, None)
    s = mitigated.sum()
    if s > 0:
        mitigated = mitigated / s
    out: Dict[str, float] = {}
    for i, p in enumerate(mitigated):
        if p <= 1e-12:
            continue
        out[format(i, f"0{width}b")] = float(p * shots)
    return out


def zne_extrapolate(
    scale_results: List[Tuple[float, Mapping[str, float]]],
    *,
    metric: str = "expectation",
    observable_fn=None,
) -> Dict[str, object]:
    """Linear zero-noise extrapolation over noise scale factors.

    scale_results: list of (scale, counts_or_probs_or_scalar)
    If observable_fn is provided, it maps counts → float; else metric must be precomputed
    by passing scalars as the second element.
    """
    xs = []
    ys = []
    raw = []
    for scale, payload in scale_results:
        xs.append(float(scale))
        if observable_fn is not None and not isinstance(payload, (int, float)):
            y = float(observable_fn(payload))
        elif isinstance(payload, (int, float)):
            y = float(payload)
        elif isinstance(payload, dict) and metric in payload:
            y = float(payload[metric])
        else:
            raise SimulationError("ZNE payload must be a scalar or provide observable_fn")
        ys.append(y)
        raw.append({"scale": float(scale), "value": y})
    if len(xs) < 2:
        raise SimulationError("ZNE needs at least two noise scales")
    # Fit y = a + b * x ; report a as zero-noise estimate
    coeff = np.polyfit(xs, ys, deg=1)
    zero = float(coeff[1])  # intercept for polyfit deg=1 is coeff[1] when y=c0*x + c1... wait
    # np.polyfit deg=1 returns [slope, intercept]
    slope, intercept = float(coeff[0]), float(coeff[1])
    return {
        "zero_noise_estimate": intercept,
        "slope": slope,
        "points": raw,
        "method": "linear",
    }


def fold_noise_scale(circuit, scale: float):
    """Local unitary folding approximation: repeat each non-measure gate odd times.

    scale≈1 → original; scale≈3 → each gate G → G G† G, etc.
    """
    from qiskit import QuantumCircuit

    scale = max(1.0, float(scale))
    # Number of fold repetitions (must be odd): 1, 3, 5, ...
    folds = int(round(scale))
    if folds % 2 == 0:
        folds += 1
    folds = max(1, folds)
    out = QuantumCircuit(circuit.num_qubits, circuit.num_clbits)
    for inst in circuit.data:
        op = inst.operation
        if op.name in ("measure", "barrier", "reset", "delay"):
            out.append(op, inst.qubits, inst.clbits)
            continue
        # Apply G (G† G)^{k} style: for folds=1 → G; folds=3 → G G† G
        reps = folds
        # First G
        out.append(op, inst.qubits, inst.clbits)
        for _ in range((reps - 1) // 2):
            try:
                out.append(op.inverse(), inst.qubits, inst.clbits)
            except Exception:
                out.append(op, inst.qubits, inst.clbits)
            out.append(op, inst.qubits, inst.clbits)
    return out
