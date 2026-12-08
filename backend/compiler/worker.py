"""Run heavy simulation work in a child process with timeout."""
from __future__ import annotations

import multiprocessing as mp
import os
import traceback
from typing import Any, Callable, Dict, Optional

from compiler.limits import DEFAULT_WORKER_MEMORY_MB, DEFAULT_WORKER_TIMEOUT_S, ResourceLimitError

# Windows-friendly start method; set once.
try:
    mp.set_start_method("spawn", force=False)
except RuntimeError:
    pass


def _apply_memory_limit(memory_mb: Optional[int]) -> None:
    if not memory_mb or memory_mb <= 0:
        return
    # Best-effort soft limit on POSIX; Windows has no portable RLIMIT_AS.
    try:
        import resource  # type: ignore

        bytes_limit = int(memory_mb) * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (bytes_limit, bytes_limit))
    except Exception:
        pass


def _worker_main(conn, fn_name: str, args: tuple, kwargs: dict, memory_mb: Optional[int]) -> None:
    try:
        _apply_memory_limit(memory_mb)
        # Import inside the child so the parent stays light.
        from compiler import executor as executor_mod
        from compiler import variational as variational_mod
        from compiler import debug_step as debug_mod

        registry: Dict[str, Callable] = {
            "compile_and_simulate": executor_mod.compile_and_simulate,
            "run_variational": variational_mod.run_variational_job,
            "debug_step_circuit": debug_mod.debug_step_circuit,
        }
        fn = registry.get(fn_name)
        if fn is None:
            conn.send({"ok": False, "error": f"Unknown worker job: {fn_name}", "code": "unknown_job"})
            return
        result = fn(*args, **kwargs)
        conn.send({"ok": True, "result": result})
    except Exception as exc:
        code = getattr(exc, "code", None)
        conn.send(
            {
                "ok": False,
                "error": str(exc),
                "code": code or type(exc).__name__,
                "traceback": traceback.format_exc(),
            }
        )
    finally:
        try:
            conn.close()
        except Exception:
            pass


def run_in_worker(
    fn_name: str,
    *,
    args: tuple = (),
    kwargs: Optional[dict] = None,
    timeout_s: Optional[float] = None,
    memory_mb: Optional[int] = None,
) -> Any:
    """Execute a registered job in a subprocess.

    Falls back to in-process execution when QUANTAS_DISABLE_WORKER=1
    (useful for debugging and some frozen builds).
    """
    kwargs = kwargs or {}
    timeout = float(timeout_s if timeout_s is not None else os.environ.get("QUANTAS_WORKER_TIMEOUT", DEFAULT_WORKER_TIMEOUT_S))
    mem = memory_mb if memory_mb is not None else int(os.environ.get("QUANTAS_WORKER_MEMORY_MB", DEFAULT_WORKER_MEMORY_MB))

    if os.environ.get("QUANTAS_DISABLE_WORKER", "").strip() in ("1", "true", "yes"):
        from compiler import executor as executor_mod
        from compiler import variational as variational_mod
        from compiler import debug_step as debug_mod

        registry = {
            "compile_and_simulate": executor_mod.compile_and_simulate,
            "run_variational": variational_mod.run_variational_job,
            "debug_step_circuit": debug_mod.debug_step_circuit,
        }
        return registry[fn_name](*args, **kwargs)

    parent_conn, child_conn = mp.Pipe(duplex=False)
    proc = mp.Process(target=_worker_main, args=(child_conn, fn_name, args, kwargs, mem))
    proc.daemon = True
    proc.start()
    child_conn.close()
    proc.join(timeout)

    if proc.is_alive():
        proc.terminate()
        proc.join(2)
        if proc.is_alive():
            proc.kill()
            proc.join(1)
        raise ResourceLimitError(
            f"Simulation timed out after {timeout:.0f}s. "
            "Reduce shots, qubits, or raise QUANTAS_WORKER_TIMEOUT.",
            code="timeout",
        )

    if not parent_conn.poll(0.1):
        raise ResourceLimitError("Simulation worker exited without a result.", code="worker_crash")

    payload = parent_conn.recv()
    parent_conn.close()
    if not payload.get("ok"):
        code = str(payload.get("code") or "worker_error")
        message = payload.get("error") or "Simulation worker failed"
        if code in ("timeout", "max_qubits", "max_circuit_size", "worker_crash", "resource_limit"):
            raise ResourceLimitError(message, code=code)
        # Preserve semantic errors (unbound params, compile failures, etc.)
        from utils.errors import CompilationError, SimulationError

        if code in ("CompilationError",) or "parse" in message.lower():
            raise CompilationError(message)
        raise SimulationError(message)
    return payload.get("result")
