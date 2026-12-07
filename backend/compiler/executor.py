"""Executor module - glue logic that orchestrates the compilation pipeline."""
from compiler.parser import parse_qasm
from compiler.simulator import simulate, describe_circuit
from utils.errors import CompilationError, SimulationError


def _backend_info(shots, seed, method, optimization_level, noise_level):
    return {
        "name": "AerSimulator",
        "kind": "local-simulator",
        "method": method or "automatic",
        "shots": shots,
        "seed": seed,
        "optimization_level": optimization_level,
        "noise_level": noise_level,
    }


def compile_and_simulate(
    code: str,
    shots: int = 1024,
    language: str = "openqasm3",
    seed: int = None,
    method: str = "automatic",
    optimization_level: int = 1,
    noise_level: float = 0.0,
):
    """
    Complete compilation and simulation pipeline.

    Pipeline:
    1. Parse quantum code (OpenQASM 3 or Quanta) to QuantumCircuit
    2. Simulate with the configured Aer backend
    3. Return counts, circuit metrics, and backend metadata

    Returns:
        Dictionary with counts, qubits, shots, metrics, and backend info.
    """
    try:
        if language == "quanta":
            from compiler.quanta_helpers import run_quanta, QUANTA_AVAILABLE

            if not QUANTA_AVAILABLE:
                raise CompilationError(
                    "Quanta parser not available. Please install quanta-lang: "
                    "pip install quanta-lang"
                )

            # Prefer the Qiskit circuit path so metrics, seeds and noise apply
            # uniformly. Fall back to quanta.run() for programs that only the
            # Quanta runtime can execute.
            try:
                circuit = parse_qasm(code, language="quanta")
                if circuit is not None:
                    metrics = describe_circuit(circuit)
                    counts = simulate(
                        circuit,
                        shots,
                        seed=seed,
                        method=method,
                        optimization_level=optimization_level,
                        noise_level=noise_level,
                    )
                    return {
                        "counts": counts,
                        "qubits": circuit.num_qubits,
                        "shots": shots,
                        "metrics": metrics,
                        "backend": _backend_info(shots, seed, method, optimization_level, noise_level),
                    }
            except SimulationError:
                raise
            except Exception:
                pass

            try:
                result = run_quanta(code, shots=shots)
                counts = result.get("counts", {})
                num_qubits = result.get("num_qubits", 0)
                if not num_qubits and counts:
                    num_qubits = len(max(counts.keys(), key=len))
                metrics = None
                try:
                    circuit = parse_qasm(code, language="quanta")
                    if circuit is not None:
                        metrics = describe_circuit(circuit)
                except Exception:
                    metrics = None
                return {
                    "counts": counts,
                    "qubits": num_qubits,
                    "shots": result.get("shots", shots),
                    "metrics": metrics,
                    "backend": _backend_info(shots, seed, method, optimization_level, noise_level),
                }
            except (RuntimeError, SimulationError):
                pass
            except Exception as e:
                from compiler.parser import QuantaError
                from compiler.quanta_helpers import quanta_error_to_dict
                if QuantaError is not None and isinstance(e, QuantaError):
                    info = quanta_error_to_dict(e)
                    raise CompilationError(info["error"]) from e
                if not isinstance(e, (ImportError, RuntimeError)):
                    raise

        circuit = parse_qasm(code, language=language)

        if circuit is None:
            raise CompilationError(
                "OpenQASM 3 parser not available. Please install qiskit-qasm3-import: "
                "pip install qiskit-qasm3-import"
            )

        metrics = describe_circuit(circuit)
        try:
            counts = simulate(
                circuit,
                shots,
                seed=seed,
                method=method,
                optimization_level=optimization_level,
                noise_level=noise_level,
            )
            return {
                "counts": counts,
                "qubits": circuit.num_qubits,
                "shots": shots,
                "metrics": metrics,
                "backend": _backend_info(shots, seed, method, optimization_level, noise_level),
            }
        except SimulationError:
            raise
        except Exception as e:
            raise SimulationError(f"Simulation failed: {str(e)}")

    except (CompilationError, SimulationError):
        raise
    except Exception as e:
        lang_name = "Quanta" if language == "quanta" else "OpenQASM 3"
        raise CompilationError(f"Failed to parse {lang_name} code: {str(e)}")
