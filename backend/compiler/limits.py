"""Simulation resource limits for Quanta Studio."""
from __future__ import annotations

from utils.errors import SimulationError

# Soft defaults suitable for interactive local use.
MAX_QUBITS = 24
MAX_CIRCUIT_SIZE = 10_000
MAX_SHOTS = 100_000
DEFAULT_WORKER_TIMEOUT_S = 60
DEFAULT_WORKER_MEMORY_MB = 2048


class ResourceLimitError(SimulationError):
    """Raised when a job exceeds configured resource limits."""

    def __init__(self, message: str, *, code: str = "resource_limit"):
        super().__init__(message)
        self.code = code


def enforce_circuit_limits(
    circuit,
    *,
    max_qubits: int = MAX_QUBITS,
    max_size: int = MAX_CIRCUIT_SIZE,
) -> None:
    """Fail fast before expensive statevector / Aer work."""
    n_qubits = int(getattr(circuit, "num_qubits", 0) or 0)
    size = int(getattr(circuit, "size", lambda: 0)() if callable(getattr(circuit, "size", None)) else getattr(circuit, "size", 0) or 0)
    if n_qubits > max_qubits:
        raise ResourceLimitError(
            f"Circuit has {n_qubits} qubits; the interactive limit is {max_qubits}. "
            "Reduce the register size or raise QUANTAS_MAX_QUBITS for offline batch jobs.",
            code="max_qubits",
        )
    if size > max_size:
        raise ResourceLimitError(
            f"Circuit has {size} instructions; the interactive limit is {max_size}.",
            code="max_circuit_size",
        )


def clamp_shots(shots, *, max_shots: int = MAX_SHOTS) -> int:
    try:
        value = int(shots)
    except (TypeError, ValueError):
        value = 1024
    return max(1, min(max_shots, value))
