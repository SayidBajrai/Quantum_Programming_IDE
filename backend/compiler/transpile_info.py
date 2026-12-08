"""Transpile transparency: coupling maps, depth / 2Q counts vs optimization level."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap

from compiler.limits import enforce_circuit_limits
from compiler.simulator import describe_circuit
from utils.errors import SimulationError

COUPLING_PRESETS: Dict[str, List[List[int]]] = {
    "fully_connected": [],  # empty → no coupling constraint
    "linear_3": [[0, 1], [1, 2]],
    "linear_5": [[0, 1], [1, 2], [2, 3], [3, 4]],
    "ring_4": [[0, 1], [1, 2], [2, 3], [3, 0]],
    "square_4": [[0, 1], [1, 3], [3, 2], [2, 0]],
    "ibm_manila": [[0, 1], [1, 2], [2, 3], [3, 4], [1, 0], [2, 1], [3, 2], [4, 3]],
}


def list_coupling_maps() -> List[Dict[str, Any]]:
    out = []
    for name, edges in COUPLING_PRESETS.items():
        out.append(
            {
                "id": name,
                "edges": edges,
                "qubits": (max((max(e) for e in edges), default=-1) + 1) if edges else None,
            }
        )
    return out


def transpile_preview(
    circuit: QuantumCircuit,
    *,
    coupling_map: Optional[str] = "fully_connected",
    optimization_level: int = 1,
    parameters: Optional[dict] = None,
) -> Dict[str, Any]:
    from compiler.variational import bind_parameters

    if circuit.parameters:
        circuit = bind_parameters(circuit, parameters or {}, require_all=False if parameters else False)
        # For diagram/metrics allow partial bind; if still unbound, bind remaining to 0 for transpile
        if circuit.parameters:
            circuit = circuit.assign_parameters({p: 0.0 for p in circuit.parameters})

    enforce_circuit_limits(circuit)
    try:
        opt = max(0, min(3, int(optimization_level)))
    except (TypeError, ValueError):
        opt = 1

    cmap_name = coupling_map or "fully_connected"
    edges = COUPLING_PRESETS.get(cmap_name)
    if edges is None and cmap_name != "fully_connected":
        raise SimulationError(f"Unknown coupling map: {cmap_name}")

    kwargs: Dict[str, Any] = {"optimization_level": opt}
    if edges:
        kwargs["coupling_map"] = CouplingMap(edges)
        # Basis for routing demos
        kwargs["basis_gates"] = ["id", "rz", "sx", "x", "cx", "measure"]

    try:
        transpiled = transpile(circuit, **kwargs)
    except Exception as exc:
        raise SimulationError(f"Transpile failed: {exc}") from exc

    original = describe_circuit(circuit)
    after = describe_circuit(transpiled)
    try:
        text = str(transpiled.draw(output="text", fold=-1))
    except Exception:
        text = ""

    return {
        "coupling_map": cmap_name,
        "optimization_level": opt,
        "original": original,
        "transpiled": after,
        "depth_delta": after["depth"] - original["depth"],
        "two_qubit_delta": after["two_qubit_gates"] - original["two_qubit_gates"],
        "text": text,
    }
