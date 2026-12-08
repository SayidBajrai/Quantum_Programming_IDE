"""Richer noise models: depolarizing, T1/T2 damping, per-gate, fake backends."""
from __future__ import annotations

from typing import Any, Dict, Optional

ONE_QUBIT_GATES = ("h", "x", "y", "z", "s", "sdg", "t", "tdg", "rx", "ry", "rz", "p", "u", "id")
TWO_QUBIT_GATES = ("cx", "cy", "cz", "ch", "swap", "cp", "rzz", "crx", "cry", "crz")
THREE_QUBIT_GATES = ("ccx", "cswap")

FAKE_BACKEND_ALIASES = {
    "FakeManilaV2": "FakeManilaV2",
    "FakeLimaV2": "FakeLimaV2",
    "FakeBelemV2": "FakeBelemV2",
    "FakeJakartaV2": "FakeJakartaV2",
    "FakeNairobiV2": "FakeNairobiV2",
    "FakeCairoV2": "FakeCairoV2",
}


def build_noise_model(
    noise_level: float = 0.0,
    *,
    t1: Optional[float] = None,
    t2: Optional[float] = None,
    gate_time: float = 100e-9,
    readout_error: Optional[float] = None,
    one_qubit_error: Optional[float] = None,
    two_qubit_error: Optional[float] = None,
    per_qubit: Optional[Dict[Any, Dict[str, float]]] = None,
    fake_backend: Optional[str] = None,
):
    """Build a NoiseModel from simple IDE toggles.

    Returns None when noise is disabled.
    """
    if fake_backend:
        model = _from_fake_backend(fake_backend)
        if model is not None:
            return model

    try:
        level = float(noise_level or 0.0)
    except (TypeError, ValueError):
        level = 0.0

    use_t1t2 = t1 is not None or t2 is not None
    if level <= 0 and not use_t1t2 and not one_qubit_error and not two_qubit_error and not per_qubit:
        return None

    from qiskit_aer.noise import (
        NoiseModel,
        ReadoutError,
        depolarizing_error,
        thermal_relaxation_error,
    )

    noise_model = NoiseModel()
    level = max(0.0, min(0.5, level))
    p1 = max(0.0, min(0.5, float(one_qubit_error if one_qubit_error is not None else level)))
    p2 = max(
        0.0,
        min(0.5, float(two_qubit_error if two_qubit_error is not None else min(level * 3.0, 0.5))),
    )
    p3 = min(p2 * 1.5, 0.5)
    p_ro = max(0.0, min(0.5, float(readout_error if readout_error is not None else level)))

    if use_t1t2:
        t1_us = float(t1 if t1 is not None else (t2 or 50.0))
        t2_us = float(t2 if t2 is not None else min(t1_us, t1_us))
        # Convert µs → seconds for Aer thermal_relaxation_error
        t1_s = max(t1_us, 1e-6) * 1e-6
        t2_s = max(min(t2_us, 2.0 * t1_us), 1e-6) * 1e-6
        gt = max(float(gate_time), 1e-12)
        err1 = thermal_relaxation_error(t1_s, t2_s, gt)
        err2 = thermal_relaxation_error(t1_s, t2_s, gt).tensor(
            thermal_relaxation_error(t1_s, t2_s, gt)
        )
        noise_model.add_all_qubit_quantum_error(err1, list(ONE_QUBIT_GATES))
        noise_model.add_all_qubit_quantum_error(err2, list(TWO_QUBIT_GATES))
    else:
        if p1 > 0:
            noise_model.add_all_qubit_quantum_error(depolarizing_error(p1, 1), list(ONE_QUBIT_GATES))
        if p2 > 0:
            noise_model.add_all_qubit_quantum_error(depolarizing_error(p2, 2), list(TWO_QUBIT_GATES))
        if p3 > 0:
            noise_model.add_all_qubit_quantum_error(depolarizing_error(p3, 3), list(THREE_QUBIT_GATES))

    if p_ro > 0:
        readout = ReadoutError([[1 - p_ro, p_ro], [p_ro, 1 - p_ro]])
        noise_model.add_all_qubit_readout_error(readout)

    if per_qubit:
        for qubit, cfg in per_qubit.items():
            try:
                q = int(qubit)
            except (TypeError, ValueError):
                continue
            q_p1 = float(cfg.get("one_qubit_error", p1) or 0)
            q_ro = float(cfg.get("readout_error", p_ro) or 0)
            if q_p1 > 0:
                noise_model.add_quantum_error(depolarizing_error(q_p1, 1), ["x", "h", "sx", "id"], [q])
            if q_ro > 0:
                noise_model.add_readout_error(ReadoutError([[1 - q_ro, q_ro], [q_ro, 1 - q_ro]]), [q])

    return noise_model


def _from_fake_backend(name: str):
    alias = FAKE_BACKEND_ALIASES.get(name, name)
    try:
        import importlib

        # Prefer qiskit_ibm_runtime.fake_provider, fall back to qiskit.providers.fake_provider
        mod = None
        for path in (
            "qiskit_ibm_runtime.fake_provider",
            "qiskit.providers.fake_provider",
        ):
            try:
                mod = importlib.import_module(path)
                break
            except ImportError:
                continue
        if mod is None:
            return None
        cls = getattr(mod, alias, None)
        if cls is None:
            return None
        backend = cls()
        from qiskit_aer.noise import NoiseModel

        return NoiseModel.from_backend(backend)
    except Exception:
        return None


def list_fake_backends() -> list:
    available = []
    for name in FAKE_BACKEND_ALIASES:
        if _from_fake_backend(name) is not None:
            available.append(name)
    return available
