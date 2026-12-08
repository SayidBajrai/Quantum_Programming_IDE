"""Shot-noise confidence intervals and distribution comparison metrics."""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Mapping, Optional, Tuple


def counts_to_probs(counts: Mapping[str, int], shots: Optional[int] = None) -> Dict[str, float]:
    total = int(shots if shots is not None else sum(int(v) for v in counts.values()) or 1)
    return {str(k): int(v) / total for k, v in counts.items()}


def wilson_interval(successes: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n <= 0:
        return (0.0, 0.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    centre = p + z2 / (2.0 * n)
    margin = z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)
    low = max(0.0, (centre - margin) / denom)
    high = min(1.0, (centre + margin) / denom)
    return (low, high)


def shot_confidence_intervals(
    counts: Mapping[str, int],
    shots: Optional[int] = None,
    *,
    z: float = 1.96,
) -> Dict[str, Dict[str, float]]:
    total = int(shots if shots is not None else sum(int(v) for v in counts.values()) or 0)
    out: Dict[str, Dict[str, float]] = {}
    for state, count in counts.items():
        c = int(count)
        p = c / total if total else 0.0
        low, high = wilson_interval(c, total, z=z)
        out[str(state)] = {
            "count": c,
            "probability": p,
            "ci_low": low,
            "ci_high": high,
            "ci_level": 0.95,
        }
    return out


def total_variation_distance(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(float(p.get(k, 0.0)) - float(q.get(k, 0.0))) for k in keys)


def classical_fidelity(p: Mapping[str, float], q: Mapping[str, float]) -> float:
    """Bhattacharyya coefficient / classical fidelity of two probability distributions."""
    keys = set(p) | set(q)
    return sum(math.sqrt(max(0.0, float(p.get(k, 0.0))) * max(0.0, float(q.get(k, 0.0)))) for k in keys)


def compare_distributions(
    ideal_counts: Mapping[str, int],
    noisy_counts: Mapping[str, int],
    *,
    ideal_shots: Optional[int] = None,
    noisy_shots: Optional[int] = None,
) -> Dict[str, float]:
    p = counts_to_probs(ideal_counts, ideal_shots)
    q = counts_to_probs(noisy_counts, noisy_shots)
    return {
        "total_variation_distance": total_variation_distance(p, q),
        "classical_fidelity": classical_fidelity(p, q),
    }


def statevector_fidelity(psi, phi) -> float:
    import numpy as np

    a = np.asarray(psi, dtype=complex).reshape(-1)
    b = np.asarray(phi, dtype=complex).reshape(-1)
    if a.size != b.size:
        raise ValueError("Statevectors must have the same dimension")
    a = a / (np.linalg.norm(a) or 1.0)
    b = b / (np.linalg.norm(b) or 1.0)
    return float(abs(np.vdot(a, b)) ** 2)


def entanglement_entropy(statevector, qubit_indices: Optional[Iterable[int]] = None) -> float:
    """Von Neumann entropy of a qubit subsystem (default: qubit 0)."""
    import numpy as np

    psi = np.asarray(statevector, dtype=complex).reshape(-1)
    n = int(round(math.log2(psi.size)))
    if 2**n != psi.size:
        raise ValueError("Statevector length is not a power of 2")
    indices = list(qubit_indices) if qubit_indices is not None else [0]
    # Qiskit little-endian: qubit 0 is the least significant bit.
    kept = sorted(set(indices))
    traced = [q for q in range(n) if q not in kept]
    rho = psi.reshape([2] * n)
    # Move kept axes to the front, then reshape to (2^k, 2^{n-k})
    order = kept + traced
    rho = np.transpose(rho, order).reshape(2 ** len(kept), 2 ** len(traced))
    # Partial trace over traced qubits → density matrix on kept
    dm = rho @ rho.conj().T
    evals = np.linalg.eigvalsh(dm)
    evals = evals[evals > 1e-15]
    return float(-np.sum(evals * np.log2(evals)))


def concurrence_two_qubit(statevector) -> float:
    """Wootters concurrence for a pure two-qubit state."""
    import numpy as np

    psi = np.asarray(statevector, dtype=complex).reshape(-1)
    if psi.size != 4:
        raise ValueError("Concurrence helper expects a 2-qubit statevector")
    psi = psi / (np.linalg.norm(psi) or 1.0)
    # |ψ⟩ = a|00⟩ + b|01⟩ + c|10⟩ + d|11⟩
    a, b, c, d = psi
    return float(2.0 * abs(a * d - b * c))
