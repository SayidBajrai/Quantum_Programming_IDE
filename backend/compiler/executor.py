"""Executor module - glue logic that orchestrates the compilation pipeline."""
from compiler.parser import parse_qasm
from compiler.simulator import simulate, describe_circuit
from compiler.limits import enforce_circuit_limits, clamp_shots
from compiler.stats_utils import shot_confidence_intervals, compare_distributions, counts_to_probs
from utils.errors import CompilationError, SimulationError


def _backend_info(shots, seed, method, optimization_level, noise_level, extra=None):
    info = {
        "name": "AerSimulator",
        "kind": "local-simulator",
        "method": method or "automatic",
        "shots": shots,
        "seed": seed,
        "optimization_level": optimization_level,
        "noise_level": noise_level,
    }
    if extra:
        info.update(extra)
    return info


def _enrich_counts(counts, shots, *, noise_level=0.0, compare_ideal=None):
    """Attach shot-noise CIs and optional ideal-vs-noisy comparison."""
    intervals = shot_confidence_intervals(counts, shots)
    payload = {
        "confidence_intervals": intervals,
    }
    if compare_ideal is not None:
        payload["comparison"] = compare_distributions(
            compare_ideal,
            counts,
            ideal_shots=shots,
            noisy_shots=shots,
        )
        payload["ideal_counts"] = compare_ideal
        payload["ideal_probs"] = counts_to_probs(compare_ideal, shots)
    return payload


def compile_and_simulate(
    code: str,
    shots: int = 1024,
    language: str = "openqasm3",
    seed: int = None,
    method: str = "automatic",
    optimization_level: int = 1,
    noise_level: float = 0.0,
    parameters: dict = None,
    noise_options: dict = None,
    mitigate_readout: bool = False,
    zne: bool = False,
    compare_ideal: bool = False,
    hardware_backend: str = "aer",
):
    """
    Complete compilation and simulation pipeline.

    Pipeline:
    1. Parse quantum code (OpenQASM 3 or Quanta) to QuantumCircuit
    2. Enforce resource limits
    3. Simulate with the configured Aer backend (optional mitigation / ideal compare)
    4. Return counts, circuit metrics, confidence intervals, and backend metadata
    """
    shots = clamp_shots(shots)
    noise_options = noise_options or {}
    parameters = parameters or {}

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
                    return _simulate_circuit(
                        circuit,
                        shots=shots,
                        seed=seed,
                        method=method,
                        optimization_level=optimization_level,
                        noise_level=noise_level,
                        parameters=parameters,
                        noise_options=noise_options,
                        mitigate_readout=mitigate_readout,
                        zne=zne,
                        compare_ideal=compare_ideal,
                        hardware_backend=hardware_backend,
                    )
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
                enriched = _enrich_counts(counts, result.get("shots", shots))
                return {
                    "counts": counts,
                    "qubits": num_qubits,
                    "shots": result.get("shots", shots),
                    "metrics": metrics,
                    "backend": _backend_info(shots, seed, method, optimization_level, noise_level),
                    **enriched,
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

        return _simulate_circuit(
            circuit,
            shots=shots,
            seed=seed,
            method=method,
            optimization_level=optimization_level,
            noise_level=noise_level,
            parameters=parameters,
            noise_options=noise_options,
            mitigate_readout=mitigate_readout,
            zne=zne,
            compare_ideal=compare_ideal,
            hardware_backend=hardware_backend,
        )

    except (CompilationError, SimulationError):
        raise
    except Exception as e:
        lang_name = "Quanta" if language == "quanta" else "OpenQASM 3"
        raise CompilationError(f"Failed to parse {lang_name} code: {str(e)}")


def _simulate_circuit(
    circuit,
    *,
    shots,
    seed,
    method,
    optimization_level,
    noise_level,
    parameters,
    noise_options,
    mitigate_readout,
    zne,
    compare_ideal,
    hardware_backend="aer",
):
    enforce_circuit_limits(circuit)
    metrics = describe_circuit(circuit)
    free_params = [str(getattr(p, "name", p)) for p in circuit.parameters]

    sim_kwargs = dict(
        shots=shots,
        seed=seed,
        method=method,
        optimization_level=optimization_level,
        noise_level=noise_level,
        noise_options=noise_options,
        parameter_values=parameters or None,
        allow_unbound=False,
    )

    ideal_counts = None
    if compare_ideal and (noise_level > 0 or noise_options):
        ideal_counts = simulate(
            circuit,
            shots=shots,
            seed=seed,
            method=method,
            optimization_level=optimization_level,
            noise_level=0.0,
            noise_options={},
            parameter_values=parameters or None,
            allow_unbound=False,
        )

    if hardware_backend and hardware_backend not in ("aer", "local"):
        from compiler.hardware import run_on_backend
        from compiler.variational import bind_parameters

        bound = bind_parameters(circuit, parameters, require_all=True) if circuit.parameters else circuit
        hw = run_on_backend(
            bound,
            backend_id=hardware_backend,
            shots=shots,
            seed=seed,
            method=method,
            optimization_level=optimization_level,
            noise_level=0.0,
        )
        counts = hw["counts"]
        enriched = _enrich_counts(counts, shots, compare_ideal=ideal_counts)
        return {
            "counts": counts,
            "qubits": circuit.num_qubits,
            "shots": shots,
            "metrics": metrics,
            "parameters_used": parameters,
            "free_parameters": free_params,
            "backend": _backend_info(
                shots, seed, method, optimization_level, 0.0,
                {"name": hw.get("backend"), "kind": "hardware", "device": hw.get("device")},
            ),
            **enriched,
        }

    counts = simulate(circuit, **sim_kwargs)
    raw_counts = dict(counts)
    mitigated = None
    zne_result = None

    if mitigate_readout:
        from compiler.mitigation import mitigate_readout_counts

        readout_p = float(
            (noise_options or {}).get("readout_error", noise_level) or noise_level or 0.0
        )
        mitigated_map = mitigate_readout_counts(
            counts, n_qubits=circuit.num_qubits, readout_error=readout_p
        )
        # Convert quasi-counts to integer display counts (rounded)
        mitigated = {k: int(round(v)) for k, v in mitigated_map.items() if round(v) > 0}
        counts = mitigated

    if zne and (noise_level > 0 or noise_options):
        from compiler.mitigation import fold_noise_scale, zne_extrapolate

        scales = [1.0, 3.0]
        scale_points = []
        for scale in scales:
            folded = fold_noise_scale(circuit, scale)
            # Bind params on folded circuit if needed
            from compiler.variational import bind_parameters

            if folded.parameters:
                folded = bind_parameters(folded, parameters, require_all=True)
            c = simulate(
                folded,
                shots=shots,
                seed=seed,
                method=method,
                optimization_level=optimization_level,
                noise_level=noise_level,
                noise_options=noise_options,
                parameter_values=None,
                allow_unbound=False,
            )
            # Use probability of most likely bitstring as scalar proxy
            top = max(c.items(), key=lambda kv: kv[1])[1] / max(shots, 1)
            scale_points.append((scale, top))
        zne_result = zne_extrapolate(scale_points)

    enriched = _enrich_counts(counts, shots, compare_ideal=ideal_counts)
    result = {
        "counts": counts,
        "qubits": circuit.num_qubits,
        "shots": shots,
        "metrics": metrics,
        "parameters_used": parameters,
        "free_parameters": free_params,
        "backend": _backend_info(shots, seed, method, optimization_level, noise_level),
        **enriched,
    }
    if mitigate_readout:
        result["raw_counts"] = raw_counts
        result["mitigated_counts"] = mitigated
        result["mitigation"] = {"readout": True}
    if zne_result:
        result["zne"] = zne_result
    return result
