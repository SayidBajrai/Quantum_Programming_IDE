"""
Quanta Studio desktop entry for the frozen QuantaStudio.exe build.

Default mode launches the same PowerShell WebView2 shell as start_app.bat
(desktop/start_app.ps1). Pass --server to run only the local Flask backend.
"""
from __future__ import annotations

import os
import sys


PORT = 5010


def project_root() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def configure_import_path() -> None:
    if getattr(sys, "frozen", False):
        return
    backend = os.path.join(project_root(), "backend")
    if backend not in sys.path:
        sys.path.insert(0, backend)


def resolve_start_app_ps1() -> str:
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", "")
        bundled = os.path.join(meipass, "desktop", "start_app.ps1")
        if os.path.isfile(bundled):
            return bundled
    path = os.path.join(project_root(), "desktop", "start_app.ps1")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Missing launcher script: {path}")
    return path


def redirect_server_logs() -> None:
    out_path = os.environ.get("QUANTA_SERVER_OUT", "").strip()
    err_path = os.environ.get("QUANTA_SERVER_ERR", "").strip()
    if out_path:
        sys.stdout = open(out_path, "w", encoding="utf-8", buffering=1)
    if err_path:
        sys.stderr = open(err_path, "w", encoding="utf-8", buffering=1)


def run_server() -> int:
    configure_import_path()
    redirect_server_logs()
    os.environ.setdefault("FLASK_ENV", "production")
    os.environ.setdefault("FLASK_DEBUG", "0")
    import app as flask_app

    flask_app.app.run(
        host="127.0.0.1",
        port=PORT,
        debug=False,
        use_reloader=False,
        threaded=True,
    )
    return 0


def run_desktop_shell() -> int:
    if sys.platform != "win32":
        print("Quanta Studio desktop build requires Windows.", file=sys.stderr)
        return 1

    import subprocess

    root = project_root()
    ps1 = resolve_start_app_ps1()
    env = os.environ.copy()
    env["QUANTA_ROOT"] = root
    env["QUANTA_SERVER_EXE"] = sys.executable
    env["QUANTA_SERVER_ARGS"] = "--server"

    creationflags = 0
    if hasattr(subprocess, "CREATE_NO_WINDOW"):
        creationflags = subprocess.CREATE_NO_WINDOW

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-STA",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            ps1,
        ],
        cwd=root,
        env=env,
        creationflags=creationflags,
    )
    return int(completed.returncode or 0)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--server" in args:
        return run_server()
    return run_desktop_shell()


if __name__ == "__main__":
    raise SystemExit(main())
