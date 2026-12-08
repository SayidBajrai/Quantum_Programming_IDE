"""Optional hardware backends (IBM Runtime, Braket). Aer remains the default."""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from utils.errors import SimulationError


def list_backends() -> Dict[str, Any]:
    return {
        "default": "aer",
        "backends": [
            {
                "id": "aer",
                "name": "Qiskit Aer (local)",
                "available": True,
                "requires": [],
            },
            {
                "id": "ibm_runtime",
                "name": "IBM Quantum Runtime",
                "available": _ibm_available(),
                "requires": ["qiskit-ibm-runtime", "IBM_QUANTUM_TOKEN or QISKIT_IBM_TOKEN"],
            },
            {
                "id": "braket",
                "name": "Amazon Braket",
                "available": _braket_available(),
                "requires": ["amazon-braket-sdk", "AWS credentials"],
            },
        ],
    }


def _ibm_available() -> bool:
    try:
        import qiskit_ibm_runtime  # noqa: F401
        return bool(os.environ.get("IBM_QUANTUM_TOKEN") or os.environ.get("QISKIT_IBM_TOKEN"))
    except ImportError:
        return False


def _braket_available() -> bool:
    try:
        import braket.aws  # noqa: F401
        return True
    except ImportError:
        return False


def run_on_backend(
    circuit,
    *,
    backend_id: str = "aer",
    shots: int = 1024,
    seed: Optional[int] = None,
    **kwargs,
) -> Dict[str, Any]:
    """Dispatch to Aer by default; optional cloud backends when configured."""
    backend_id = (backend_id or "aer").lower()
    if backend_id in ("aer", "local", ""):
        from compiler.simulator import simulate

        counts = simulate(circuit, shots=shots, seed=seed, **kwargs)
        return {"counts": counts, "backend": "aer"}

    if backend_id in ("ibm_runtime", "ibm"):
        return _run_ibm(circuit, shots=shots)

    if backend_id == "braket":
        return _run_braket(circuit, shots=shots)

    raise SimulationError(f"Unknown backend: {backend_id}")


def _run_ibm(circuit, *, shots: int) -> Dict[str, Any]:
    token = os.environ.get("IBM_QUANTUM_TOKEN") or os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        raise SimulationError(
            "IBM Runtime requires IBM_QUANTUM_TOKEN (or QISKIT_IBM_TOKEN) and qiskit-ibm-runtime."
        )
    try:
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler
    except ImportError as exc:
        raise SimulationError("Install qiskit-ibm-runtime to use IBM backends.") from exc

    service = QiskitRuntimeService(channel="ibm_quantum", token=token)
    backend = service.least_busy(operational=True, simulator=True)
    sampler = Sampler(backend)
    job = sampler.run([circuit], shots=shots)
    result = job.result()
    # Best-effort count extraction across SamplerV2 result shapes
    try:
        pub = result[0]
        data = pub.data
        # BitArray-like
        counts = dict(data.meas.get_counts()) if hasattr(data, "meas") else {}
    except Exception:
        counts = {}
    return {"counts": counts, "backend": "ibm_runtime", "device": getattr(backend, "name", str(backend))}


def _run_braket(circuit, *, shots: int) -> Dict[str, Any]:
    try:
        from qiskit_braket_provider import BraketLocalBackend
    except ImportError as exc:
        raise SimulationError(
            "Braket support needs amazon-braket-sdk and qiskit-braket-provider."
        ) from exc
    backend = BraketLocalBackend()
    job = backend.run(circuit, shots=shots)
    counts = dict(job.result().get_counts())
    return {"counts": counts, "backend": "braket", "device": "BraketLocalBackend"}
