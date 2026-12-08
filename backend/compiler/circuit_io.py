"""Circuit Builder round-trip helpers and export formats."""
from __future__ import annotations

import json
import math
import re
from typing import Any, Dict, List, Optional

from qiskit import QuantumCircuit

from utils.errors import SimulationError

SUPPORTED_BUILDER_GATES = {
    "h", "x", "y", "z", "s", "sdg", "t", "tdg",
    "rx", "ry", "rz", "p", "u",
    "cx", "cy", "cz", "ch", "swap", "cp", "rzz",
    "ccx", "cswap", "measure", "barrier",
}


def circuit_to_builder_state(circuit: QuantumCircuit) -> Dict[str, Any]:
    """Convert a QuantumCircuit into Circuit Builder canvas JSON."""
    gates: List[Dict[str, Any]] = []
    # Column assignment: pack by earliest free column per qubit
    occupied: Dict[int, set] = {}
    next_id = 0

    def allocate_column(qubits: List[int]) -> int:
        col = 0
        while True:
            if all(col not in occupied.get(q, set()) for q in qubits):
                for q in qubits:
                    occupied.setdefault(q, set()).add(col)
                return col
            col += 1

    for inst in circuit.data:
        op = inst.operation
        name = op.name
        if name == "barrier":
            continue
        qubits = [circuit.find_bit(q).index for q in inst.qubits]
        params = [float(p) if isinstance(p, (int, float)) else str(p) for p in getattr(op, "params", [])]
        col = allocate_column(qubits)
        entry: Dict[str, Any] = {
            "id": f"g{next_id}",
            "gate": name,
            "qubit": qubits[0] if qubits else 0,
            "column": col,
            "params": {},
        }
        next_id += 1
        if name in ("rx", "ry", "rz", "p") and params:
            entry["params"] = {"theta": float(params[0])}
        elif name == "u" and len(params) >= 3:
            entry["params"] = {"theta": float(params[0]), "phi": float(params[1]), "lam": float(params[2])}
        elif name in ("cp", "rzz") and params:
            entry["params"] = {"theta": float(params[0])}
            if len(qubits) >= 2:
                entry["targetQubit"] = qubits[1]
        elif name == "ccx" and len(qubits) >= 3:
            entry["qubit"] = qubits[0]
            entry["control2"] = qubits[1]
            entry["targetQubit"] = qubits[2]
        elif not _is_single(name) and len(qubits) >= 2:
            entry["targetQubit"] = qubits[1]
        gates.append(entry)

    return {
        "qubits": int(circuit.num_qubits),
        "gates": gates,
    }


def _is_single(name: str) -> bool:
    return name in {
        "h", "x", "y", "z", "s", "sdg", "t", "tdg", "rx", "ry", "rz", "p", "u", "id", "measure",
    }


def builder_state_to_qasm(state: Dict[str, Any]) -> str:
    """Generate OpenQASM 3 from a builder state dict."""
    n = int(state.get("qubits", 1))
    gates = state.get("gates") or []
    lines = [
        "OPENQASM 3;",
        'include "stdgates.inc";',
        "",
        f"qubit[{n}] q;",
        f"bit[{n}] c;",
        "",
    ]
    for g in sorted(gates, key=lambda x: (int(x.get("column", 0)), int(x.get("qubit", 0)))):
        name = str(g.get("gate", "")).lower()
        q = int(g.get("qubit", 0))
        t = g.get("targetQubit")
        params = g.get("params") or {}
        theta = params.get("theta", math.pi / 2)
        if name == "measure":
            lines.append(f"measure q[{q}] -> c[{q}];")
        elif name in ("rx", "ry", "rz"):
            lines.append(f"{name}({_fmt(theta)}) q[{q}];")
        elif name == "p":
            lines.append(f"p({_fmt(theta)}) q[{q}];")
        elif name == "u":
            phi = params.get("phi", 0)
            lam = params.get("lam", 0)
            lines.append(f"u({_fmt(theta)}, {_fmt(phi)}, {_fmt(lam)}) q[{q}];")
        elif name == "ccx":
            c2 = int(g.get("control2", q + 1))
            tgt = int(t if t is not None else c2 + 1)
            lines.append(f"ccx q[{q}], q[{c2}], q[{tgt}];")
        elif name in ("cx", "cy", "cz", "ch", "swap", "cp", "rzz"):
            tgt = int(t if t is not None else q + 1)
            if name in ("cp", "rzz"):
                lines.append(f"{name}({_fmt(theta)}) q[{q}], q[{tgt}];")
            else:
                lines.append(f"{name} q[{q}], q[{tgt}];")
        elif name in SUPPORTED_BUILDER_GATES:
            lines.append(f"{name} q[{q}];")
        else:
            # Custom block: emit as comment + barrier placeholder
            lines.append(f"// custom:{name}")
    return "\n".join(lines) + "\n"


def _fmt(v: float) -> str:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return str(v)
    if abs(x - math.pi) < 1e-9:
        return "pi"
    if abs(x - math.pi / 2) < 1e-9:
        return "pi/2"
    if abs(x - math.pi / 4) < 1e-9:
        return "pi/4"
    if abs(x + math.pi / 2) < 1e-9:
        return "-pi/2"
    return f"{x:.6g}"


def export_qiskit_python(circuit: QuantumCircuit) -> str:
    lines = [
        "from qiskit import QuantumCircuit",
        "",
        f"qc = QuantumCircuit({circuit.num_qubits}, {circuit.num_clbits})",
    ]
    for inst in circuit.data:
        op = inst.operation
        qs = [circuit.find_bit(q).index for q in inst.qubits]
        cs = [circuit.find_bit(c).index for c in inst.clbits]
        name = op.name
        params = getattr(op, "params", [])
        if name == "measure" and qs and cs:
            lines.append(f"qc.measure({qs[0]}, {cs[0]})")
        elif name == "barrier":
            lines.append(f"qc.barrier({', '.join(str(q) for q in qs)})")
        elif params:
            pstr = ", ".join(_py_num(p) for p in params)
            qstr = ", ".join(str(q) for q in qs)
            lines.append(f"qc.{name}({pstr}, {qstr})")
        else:
            qstr = ", ".join(str(q) for q in qs)
            lines.append(f"qc.{name}({qstr})")
    lines.append("")
    return "\n".join(lines)


def _py_num(p) -> str:
    if isinstance(p, (int, float)):
        return repr(float(p))
    return repr(str(p))


def export_quantikz(circuit: QuantumCircuit) -> str:
    """Minimal quantikz LaTeX export."""
    n = circuit.num_qubits
    # Column-major simple dump
    cols: List[List[str]] = []
    # One instruction per column for readability
    for inst in circuit.data:
        op = inst.operation
        qs = [circuit.find_bit(q).index for q in inst.qubits]
        slot = [r"\qw" for _ in range(n)]
        name = op.name.upper()
        if op.name == "measure" and qs:
            slot[qs[0]] = r"\meter"
        elif op.name == "cx" and len(qs) == 2:
            c, t = qs
            slot[c] = r"\ctrl{" + str(t - c) + "}"
            slot[t] = r"\targ"
        elif len(qs) == 1:
            label = name
            if op.params:
                label = f"{name}({','.join(str(p) for p in op.params)})"
            slot[qs[0]] = r"\gate{" + label + "}"
        else:
            for q in qs:
                slot[q] = r"\gate{" + name + "}"
        cols.append(slot)

    rows = []
    for q in range(n):
        parts = [col[q] for col in cols] + [r"\qw"]
        rows.append(" & ".join(parts) + r" \\")
    body = "\n".join(rows)
    return (
        "\\begin{quantikz}\n"
        f"{body}\n"
        "\\end{quantikz}\n"
    )


def export_svg(circuit: QuantumCircuit) -> str:
    try:
        drawer = circuit.draw(output="mpl", fold=-1)
        import io
        import matplotlib.pyplot as plt

        buf = io.BytesIO()
        drawer.figure.savefig(buf, format="svg", bbox_inches="tight")
        plt.close(drawer.figure)
        return buf.getvalue().decode("utf-8")
    except Exception:
        # Text fallback wrapped as SVG
        text = str(circuit.draw(output="text", fold=-1))
        escaped = (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        lines = escaped.splitlines() or [""]
        height = 20 + 16 * len(lines)
        width = 12 * max(len(l) for l in lines) + 40
        tspans = "\n".join(
            f'<tspan x="12" dy="{"1.2em" if i else "0"}">{line}</tspan>'
            for i, line in enumerate(lines)
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
            f'<rect width="100%" height="100%" fill="#0f0f0f"/>'
            f'<text x="12" y="24" fill="#10b981" font-family="monospace" font-size="14">{tspans}</text>'
            f"</svg>"
        )


def parse_qasm_to_builder(code: str, language: str = "openqasm3") -> Dict[str, Any]:
    from compiler.parser import parse_qasm

    circuit = parse_qasm(code, language=language)
    if circuit is None:
        raise SimulationError("Parser unavailable")
    return circuit_to_builder_state(circuit)
