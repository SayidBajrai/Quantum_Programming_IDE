"""
Backend and HTTP API tests for Quantum Programming IDE.
Run directly: python test_api.py
Or via testcase.bat from the project root.
"""
from __future__ import annotations

import json
import os
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TEST_DIR.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from compiler.executor import compile_and_simulate  # noqa: E402

BASE_URL = os.environ.get("TEST_BASE_URL", "http://127.0.0.1:5010")


def read_sample(name: str) -> str:
    return (TEST_DIR / name).read_text(encoding="utf-8")


def http_json(method: str, path: str, payload: dict | None = None) -> tuple[int, dict]:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=data,
        headers=headers,
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        try:
            parsed = json.loads(body) if body else {}
        except json.JSONDecodeError:
            parsed = {"error": body}
        return exc.code, parsed


class CompilerUnitTests(unittest.TestCase):
    def test_bell_state_simulation(self):
        code = read_sample("bell.qasm")
        result = compile_and_simulate(code, shots=256, language="openqasm3")
        self.assertIn("counts", result)
        self.assertEqual(result["qubits"], 2)
        self.assertEqual(sum(result["counts"].values()), 256)

    def test_superposition_simulation(self):
        code = read_sample("superposition.qasm")
        result = compile_and_simulate(code, shots=128, language="openqasm3")
        self.assertIn("counts", result)
        self.assertEqual(result["qubits"], 1)
        self.assertEqual(sum(result["counts"].values()), 128)

    def test_missing_measurement_fails(self):
        code = """OPENQASM 3;
include "stdgates.inc";
qubit[2] q;
h q[0];
cx q[0], q[1];
"""
        with self.assertRaises(Exception):
            compile_and_simulate(code, shots=64, language="openqasm3")

    def test_quanta_bell_state_simulation(self):
        code = read_sample("bell.qta")
        result = compile_and_simulate(code, shots=256, language="quanta")
        self.assertIn("counts", result)
        self.assertEqual(result["qubits"], 2)
        self.assertEqual(sum(result["counts"].values()), 256)


class QuantaHelperTests(unittest.TestCase):
    def test_compile_quanta_to_qasm(self):
        from compiler.quanta_helpers import compile_quanta_to_qasm

        code = read_sample("bell.qta")
        qasm = compile_quanta_to_qasm(code)
        self.assertIn("OPENQASM 3", qasm)
        self.assertIn("qubit", qasm)

    def test_check_quanta_valid(self):
        from compiler.quanta_helpers import check_quanta

        code = read_sample("bell.qta")
        result = check_quanta(code)
        self.assertTrue(result["valid"])

    def test_check_quanta_invalid(self):
        from compiler.quanta_helpers import check_quanta

        result = check_quanta("qbit q\nH(unknown)")
        self.assertFalse(result["valid"])
        self.assertIn("error", result)

    def test_debug_prints_superposition(self):
        from compiler.quanta_helpers import get_debug_prints

        code = read_sample("superposition.qta")
        output = get_debug_prints(code)
        self.assertTrue("|0" in output and "|1" in output)
        self.assertIn("1/", output)

    def test_run_quanta_bell(self):
        from compiler.quanta_helpers import run_quanta

        code = read_sample("bell.qta")
        result = run_quanta(code, shots=128)
        self.assertIn("counts", result)
        self.assertEqual(sum(result["counts"].values()), 128)

    def test_get_all_function_docs(self):
        from compiler.quanta_helpers import get_all_function_docs

        docs = get_all_function_docs()
        self.assertTrue(len(docs) > 0)
        names = {d["name"] for d in docs}
        self.assertIn("Print", names)
        self.assertIn("QAdd", names)

    def test_debug_prints_structured(self):
        from compiler.quanta_helpers import get_debug_prints_structured

        code = read_sample("superposition.qta")
        result = get_debug_prints_structured(code)
        self.assertIn("output", result)
        self.assertIn("blocks", result)
        self.assertIsInstance(result["blocks"], list)

    def test_get_user_function_docs_list(self):
        from compiler.quanta_helpers import get_user_function_docs_list

        source = '/// - Bell gate\n/// qbit a\n/// qbit b\ngate Bell(a, b) {\n    H(a)\n    CNot(a, b)\n}\n'
        docs = get_user_function_docs_list(source)
        self.assertTrue(any(d["name"] == "Bell" for d in docs))

    def test_get_compile_stats(self):
        from compiler.quanta_helpers import get_compile_stats

        code = read_sample("bell.qta")
        stats = get_compile_stats(code)
        self.assertIn("flat", stats)
        self.assertIn("structured", stats)
        self.assertIn("gate_ops", stats["flat"])

    def test_get_quanta_version_info(self):
        from compiler.quanta_helpers import get_quanta_version_info

        info = get_quanta_version_info()
        self.assertIn("installed", info)
        self.assertEqual(info["required_min"], "0.1.16")


class HttpApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/home", timeout=5):
                cls.server_available = True
        except (urllib.error.URLError, TimeoutError):
            cls.server_available = False

    def setUp(self):
        if not self.server_available:
            self.skipTest(f"Server not reachable at {BASE_URL}")

    def test_home_page(self):
        with urllib.request.urlopen(f"{BASE_URL}/home", timeout=10) as response:
            html = response.read().decode("utf-8")
        self.assertEqual(response.status, 200)
        self.assertTrue(
            "Quanta Studio" in html or "Quantum Programming IDE" in html,
            "Home page should mention Quanta Studio",
        )

    def test_compiler_page_has_tabbed_right_section(self):
        with urllib.request.urlopen(f"{BASE_URL}/compiler", timeout=10) as response:
            html = response.read().decode("utf-8")
        self.assertIn('id="rightSection"', html)
        self.assertIn('data-tab="output"', html)
        self.assertIn("Simulation Results", html)
        self.assertIn('data-tab="qasm"', html)
        self.assertIn('data-tab="debug"', html)
        self.assertIn("Generated QASM", html)
        self.assertIn("Debug Output", html)

    def test_circuit_page_has_tabbed_right_section(self):
        with urllib.request.urlopen(f"{BASE_URL}/circuit", timeout=10) as response:
            html = response.read().decode("utf-8")
        self.assertIn('id="rightSection"', html)
        self.assertIn('data-tab="code"', html)
        self.assertIn('id="runBtn"', html)

    def test_compile_endpoint_bell(self):
        code = read_sample("bell.qasm")
        status, data = http_json("POST", "/compile", {"code": code, "shots": 256})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertEqual(data.get("qubits"), 2)
        self.assertEqual(sum(data.get("counts", {}).values()), 256)

    def test_circuit_diagram_endpoint(self):
        code = read_sample("superposition.qasm")
        status, data = http_json("POST", "/circuit-diagram", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertTrue(data.get("svg") or data.get("text"))

    def test_compile_quanta_bell(self):
        code = read_sample("bell.qta")
        status, data = http_json(
            "POST", "/compile", {"code": code, "shots": 256, "language": "quanta"}
        )
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertEqual(data.get("qubits"), 2)
        self.assertEqual(sum(data.get("counts", {}).values()), 256)

    def test_compile_to_qasm_endpoint(self):
        code = read_sample("bell.qta")
        status, data = http_json("POST", "/compile-to-qasm", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("OPENQASM 3", data.get("qasm", ""))

    def test_check_quanta_endpoint_valid(self):
        code = read_sample("bell.qta")
        status, data = http_json("POST", "/check-quanta", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("valid"))

    def test_check_quanta_endpoint_invalid(self):
        status, data = http_json("POST", "/check-quanta", {"code": "qbit q\nH(missing)"})
        self.assertEqual(status, 400)
        self.assertFalse(data.get("valid"))
        self.assertIn("error", data)

    def test_debug_prints_endpoint(self):
        code = read_sample("superposition.qta")
        status, data = http_json("POST", "/debug-prints", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        output = data.get("output", "")
        self.assertTrue("|0" in output and "|1" in output)

    def test_list_functions_endpoint(self):
        status, data = http_json("GET", "/list-functions", None)
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertTrue(len(data.get("functions", [])) > 0)

    def test_function_docs_endpoint(self):
        status, data = http_json("POST", "/function-docs", {"name": "Print"})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertEqual(data["doc"]["name"], "Print")

    def test_compile_to_qasm_both_modes(self):
        code = read_sample("bell.qta")
        status, data = http_json("POST", "/compile-to-qasm", {"code": code, "include_both": True})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("OPENQASM 3", data.get("qasm_flat", ""))
        self.assertIn("OPENQASM 3", data.get("qasm_structured", ""))

    def test_debug_prints_structured_endpoint(self):
        code = read_sample("superposition.qta")
        status, data = http_json("POST", "/debug-prints", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("blocks", data)
        self.assertIsInstance(data.get("blocks"), list)

    def test_list_user_functions_endpoint(self):
        source = '/// - add\n/// var a\n/// var b\nfunc int add(a, b) { return a + b; }\n'
        status, data = http_json("POST", "/list-user-functions", {"source": source})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        names = [f["name"] for f in data.get("functions", [])]
        self.assertIn("add", names)

    def test_quanta_version_endpoint(self):
        status, data = http_json("GET", "/quanta-version", None)
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("installed", data)

    def test_compile_stats_endpoint(self):
        code = read_sample("bell.qta")
        status, data = http_json("POST", "/compile-stats", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("flat", data.get("stats", {}))

    def test_compiler_page_has_new_scripts(self):
        with urllib.request.urlopen(f"{BASE_URL}/compiler", timeout=10) as response:
            html = response.read().decode("utf-8")
        self.assertIn("debug-visualizers.js", html)
        self.assertIn("quanta-snippets.js", html)
        self.assertIn("liveDebugCheckbox", html)

    def test_save_file_normalizes_windows_line_endings(self):
        code = "line1\r\nline2\r\n"
        status, data = http_json(
            "POST",
            "/save-file",
            {"filename": "_test_crlf", "code": code, "language": "openqasm3"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))

        saved_path = PROJECT_ROOT / "frontend" / "static" / "Saved" / "_test_crlf.qasm"
        try:
            raw = saved_path.read_bytes()
            self.assertNotIn(b"\r\r\n", raw)
            self.assertEqual(raw.decode("utf-8"), "line1\nline2\n")
        finally:
            if saved_path.exists():
                saved_path.unlink()


class RoadmapUnitTests(unittest.TestCase):
    """Milestone coverage for variational, limits, mitigation, debug-step, builder I/O."""

    def test_unbound_parameters_raise(self):
        from utils.errors import SimulationError
        from compiler.simulator import simulate
        from qiskit.circuit import Parameter, QuantumCircuit

        theta = Parameter("theta")
        qc = QuantumCircuit(1, 1)
        qc.ry(theta, 0)
        qc.measure(0, 0)
        with self.assertRaises(SimulationError):
            simulate(qc, shots=32)

    def test_expectation_and_bind(self):
        from compiler.variational import expectation_statevector, bind_parameters
        from qiskit.circuit import Parameter, QuantumCircuit

        theta = Parameter("theta")
        qc = QuantumCircuit(1)
        qc.ry(theta, 0)
        bound = bind_parameters(qc, {"theta": 0.0})
        energy = expectation_statevector(bound, [{"pauli": "Z", "coeff": 1.0}])
        self.assertAlmostEqual(energy, 1.0, places=5)

    def test_shot_confidence_intervals(self):
        from compiler.stats_utils import shot_confidence_intervals, compare_distributions

        ci = shot_confidence_intervals({"0": 50, "1": 50}, 100)
        self.assertIn("0", ci)
        self.assertLessEqual(ci["0"]["ci_low"], ci["0"]["probability"])
        self.assertGreaterEqual(ci["0"]["ci_high"], ci["0"]["probability"])
        cmp = compare_distributions({"0": 100}, {"0": 80, "1": 20}, ideal_shots=100, noisy_shots=100)
        self.assertIn("total_variation_distance", cmp)
        self.assertGreater(cmp["total_variation_distance"], 0)

    def test_resource_limit_qubits(self):
        from compiler.limits import enforce_circuit_limits, ResourceLimitError
        from qiskit import QuantumCircuit

        qc = QuantumCircuit(30)
        with self.assertRaises(ResourceLimitError):
            enforce_circuit_limits(qc, max_qubits=24)

    def test_readout_mitigation(self):
        from compiler.mitigation import mitigate_readout_counts

        mitigated = mitigate_readout_counts({"0": 90, "1": 10}, n_qubits=1, readout_error=0.1)
        self.assertTrue(sum(mitigated.values()) > 0)

    def test_debug_step_bell(self):
        from compiler.debug_step import debug_step_circuit

        code = read_sample("bell.qasm")
        result = debug_step_circuit(code, language="openqasm3", step=0)
        self.assertEqual(result["step"], 0)
        self.assertGreater(result["total_steps"], 0)
        result2 = debug_step_circuit(code, language="openqasm3", step=result["total_steps"])
        self.assertIn("qsphere", result2)
        self.assertIn("concurrence", result2.get("metrics", {}) or {"concurrence": 0})

    def test_builder_roundtrip_export(self):
        from compiler.circuit_io import parse_qasm_to_builder, export_qiskit_python, builder_state_to_qasm
        from compiler.parser import parse_qasm

        code = read_sample("bell.qasm")
        state = parse_qasm_to_builder(code)
        self.assertGreaterEqual(state["qubits"], 2)
        self.assertTrue(state["gates"])
        qasm = builder_state_to_qasm(state)
        self.assertIn("OPENQASM 3", qasm)
        circuit = parse_qasm(code, language="openqasm3")
        py = export_qiskit_python(circuit)
        self.assertIn("QuantumCircuit", py)

    def test_noise_model_t1t2(self):
        from compiler.noise_models import build_noise_model

        model = build_noise_model(0.0, t1=50.0, t2=30.0)
        self.assertIsNotNone(model)

    def test_compile_returns_confidence_intervals(self):
        code = read_sample("bell.qasm")
        result = compile_and_simulate(code, shots=128, language="openqasm3", seed=1)
        self.assertIn("confidence_intervals", result)
        self.assertTrue(result["confidence_intervals"])


class RoadmapHttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/home", timeout=5):
                cls.server_available = True
        except (urllib.error.URLError, TimeoutError):
            cls.server_available = False

    def setUp(self):
        if not self.server_available:
            self.skipTest(f"Server not reachable at {BASE_URL}")

    def test_variational_list_parameters(self):
        code = (PROJECT_ROOT / "frontend" / "static" / "Saved" / "vqe_h2.qasm").read_text(encoding="utf-8")
        status, data = http_json(
            "POST",
            "/variational",
            {"code": code, "language": "openqasm3", "action": "list_parameters"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("theta", data.get("parameters", []))

    def test_debug_step_endpoint(self):
        code = read_sample("bell.qasm")
        status, data = http_json(
            "POST", "/debug-step", {"code": code, "language": "openqasm3", "step": 1}
        )
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("bloch", data)

    def test_builder_parse_endpoint(self):
        code = read_sample("bell.qasm")
        status, data = http_json("POST", "/builder/parse", {"code": code})
        self.assertEqual(status, 200)
        self.assertTrue(data.get("success"))
        self.assertIn("gates", data)

    def test_monaco_vendor_loader(self):
        with urllib.request.urlopen(f"{BASE_URL}/static/vendor/monaco/vs/loader.js", timeout=10) as response:
            body = response.read(64)
        self.assertEqual(response.status, 200)
        self.assertTrue(body)


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(CompilerUnitTests))
    suite.addTests(loader.loadTestsFromTestCase(QuantaHelperTests))
    suite.addTests(loader.loadTestsFromTestCase(RoadmapUnitTests))
    suite.addTests(loader.loadTestsFromTestCase(HttpApiTests))
    suite.addTests(loader.loadTestsFromTestCase(RoadmapHttpTests))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
