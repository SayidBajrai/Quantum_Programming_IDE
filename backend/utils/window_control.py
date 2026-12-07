"""
Native window control for the Quanta Studio desktop (browser --app) window.

The web UI cannot minimise, maximise or close its own browser window, so the
local server does it through the Win32 API on the window that currently has
focus. The window title must exactly match the page title: browser tabs get a
" - Microsoft Edge" / " - Google Chrome" suffix, so this only ever acts on the
chromeless app window and never on a regular browser window.
"""
import sys

SW_MAXIMIZE = 3
SW_MINIMIZE = 6
SW_RESTORE = 9
WM_CLOSE = 0x0010

ACTIONS = ('state', 'minimize', 'maximize', 'restore', 'toggle-maximize', 'close')


def _user32():
    if sys.platform != 'win32':
        return None
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.IsZoomed.argtypes = [wintypes.HWND]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    return user32


def _window_title(user32, hwnd):
    import ctypes

    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


def control_window(action, page_title):
    """Apply ``action`` to the focused app window titled ``page_title``."""
    if action not in ACTIONS:
        return {"success": False, "supported": False, "error": f"Unknown action: {action}"}

    user32 = _user32()
    if user32 is None:
        return {"success": False, "supported": False, "error": "Window control requires Windows"}

    hwnd = user32.GetForegroundWindow()
    if not hwnd or not page_title or _window_title(user32, hwnd) != page_title:
        return {"success": False, "supported": False, "error": "Not running in the Quanta Studio app window"}

    maximized = bool(user32.IsZoomed(hwnd))
    if action == 'minimize':
        user32.ShowWindow(hwnd, SW_MINIMIZE)
    elif action == 'maximize' or (action == 'toggle-maximize' and not maximized):
        user32.ShowWindow(hwnd, SW_MAXIMIZE)
    elif action == 'restore' or action == 'toggle-maximize':
        user32.ShowWindow(hwnd, SW_RESTORE)
    elif action == 'close':
        user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)

    return {"success": True, "supported": True, "maximized": bool(user32.IsZoomed(hwnd))}
