"""
Native window control for the Quanta Studio desktop (WebView2) window.

The web UI cannot move, resize, minimise, maximise or close its own window, so
the local server drives the real Win32 window. Requests are accepted only from
the loopback interface, and the foreground window title must exactly match the
page title. Browser tabs get a " - Microsoft Edge" / " - Google Chrome" suffix,
so a normal tab is never touched.
"""
import sys
import time

SW_MAXIMIZE = 3
SW_MINIMIZE = 6
SW_RESTORE = 9
WM_CLOSE = 0x0010
WM_NCLBUTTONDOWN = 0x00A1
HTCAPTION = 2

SWP_NOSIZE = 0x0001
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
VK_LBUTTON = 0x01

MIN_WINDOW_WIDTH = 960
MIN_WINDOW_HEIGHT = 640
MAX_INTERACTION_SECONDS = 30.0

RESIZE_DIRECTIONS = {
    'left': 'left',
    'right': 'right',
    'top': 'top',
    'bottom': 'bottom',
    'top-left': 'top-left',
    'topleft': 'top-left',
    'top-right': 'top-right',
    'topright': 'top-right',
    'bottom-left': 'bottom-left',
    'bottomleft': 'bottom-left',
    'bottom-right': 'bottom-right',
    'bottomright': 'bottom-right',
}

ACTIONS = (
    'state',
    'minimize',
    'maximize',
    'restore',
    'toggle-maximize',
    'close',
    'drag',
    'resize',
)


def _user32():
    if sys.platform != 'win32':
        return None
    import ctypes
    from ctypes import wintypes

    class RECT(ctypes.Structure):
        _fields_ = [
            ('left', ctypes.c_long),
            ('top', ctypes.c_long),
            ('right', ctypes.c_long),
            ('bottom', ctypes.c_long),
        ]

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.IsZoomed.argtypes = [wintypes.HWND]
    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.ReleaseCapture.restype = wintypes.BOOL
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    user32.GetCursorPos.restype = wintypes.BOOL
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    user32.GetAsyncKeyState.restype = ctypes.c_short
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.RECT = RECT
    return user32


def _window_title(user32, hwnd):
    import ctypes

    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


def _window_state(user32, hwnd):
    """Return the live window state and screen bounds."""
    bounds = None
    if hasattr(user32, 'RECT'):
        rect = user32.RECT()
        if user32.GetWindowRect(hwnd, rect):
            bounds = {
                'left': int(rect.left),
                'top': int(rect.top),
                'width': int(rect.right - rect.left),
                'height': int(rect.bottom - rect.top),
            }
    return {
        'success': True,
        'supported': True,
        'maximized': bool(user32.IsZoomed(hwnd)),
        'minimized': bool(user32.IsIconic(hwnd)),
        'bounds': bounds,
    }


def _resize_window(user32, hwnd, direction):
    """Resize live while the left mouse button stays down.

    A borderless WebView2 window cannot use the standard non-client resize
    loop, because the WebView2 input window lives in another process. Polling
    the cursor and calling SetWindowPos gives the same live feel and works
    with touchpads and multiple monitors.
    """
    import ctypes
    from ctypes import wintypes

    rect = user32.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return False
    cursor = wintypes.POINT()
    if not user32.GetCursorPos(ctypes.byref(cursor)):
        return False

    origin_x, origin_y = cursor.x, cursor.y
    left, top, right, bottom = rect.left, rect.top, rect.right, rect.bottom
    deadline = time.monotonic() + MAX_INTERACTION_SECONDS

    while time.monotonic() < deadline:
        if not (user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000):
            break
        if user32.GetCursorPos(ctypes.byref(cursor)):
            dx = cursor.x - origin_x
            dy = cursor.y - origin_y
            x1, y1, x2, y2 = left, top, right, bottom

            if 'left' in direction:
                x1 = min(left + dx, right - MIN_WINDOW_WIDTH)
            if 'right' in direction:
                x2 = max(right + dx, left + MIN_WINDOW_WIDTH)
            if 'top' in direction:
                y1 = min(top + dy, bottom - MIN_WINDOW_HEIGHT)
            if 'bottom' in direction:
                y2 = max(bottom + dy, top + MIN_WINDOW_HEIGHT)

            user32.SetWindowPos(
                hwnd,
                0,
                x1,
                y1,
                x2 - x1,
                y2 - y1,
                SWP_NOZORDER | SWP_NOACTIVATE,
            )
        time.sleep(0.016)
    return True


def _move_window(user32, hwnd):
    """Move the window with the cursor when the native move loop is unavailable."""
    import ctypes
    from ctypes import wintypes

    rect = user32.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return False
    cursor = wintypes.POINT()
    if not user32.GetCursorPos(ctypes.byref(cursor)):
        return False

    origin_x, origin_y = cursor.x, cursor.y
    left, top = rect.left, rect.top
    width, height = rect.right - rect.left, rect.bottom - rect.top
    deadline = time.monotonic() + MAX_INTERACTION_SECONDS

    while time.monotonic() < deadline:
        if not (user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000):
            break
        if user32.GetCursorPos(ctypes.byref(cursor)):
            user32.SetWindowPos(
                hwnd,
                0,
                left + cursor.x - origin_x,
                top + cursor.y - origin_y,
                width,
                height,
                SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE,
            )
        time.sleep(0.016)
    return True


def _drag_window(user32, hwnd):
    """Start the native move loop, falling back to a cursor-driven move."""
    user32.ReleaseCapture()
    user32.SendMessageW(hwnd, WM_NCLBUTTONDOWN, HTCAPTION, 0)
    if not (user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000):
        return
    # Some borderless WebView2 builds ignore the non-client mouse message;
    # move the window ourselves while the button is still held.
    if user32.IsZoomed(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
    _move_window(user32, hwnd)


def control_window(action, page_title, direction=None):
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
    if action == 'state':
        return _window_state(user32, hwnd)

    if action == 'resize':
        key = str(direction or '').strip().lower()
        normalized = RESIZE_DIRECTIONS.get(key)
        if normalized is None:
            return {"success": False, "supported": True, "error": f"Unknown resize direction: {direction}"}
        if maximized:
            return {
                "success": False,
                "supported": True,
                "maximized": True,
                "error": "Restore the window before resizing",
            }
        _resize_window(user32, hwnd, normalized)
    elif action == 'drag':
        _drag_window(user32, hwnd)
    elif action == 'minimize':
        user32.ShowWindow(hwnd, SW_MINIMIZE)
    elif action == 'maximize' or (action == 'toggle-maximize' and not maximized):
        user32.ShowWindow(hwnd, SW_MAXIMIZE)
    elif action == 'restore' or action == 'toggle-maximize':
        user32.ShowWindow(hwnd, SW_RESTORE)
    elif action == 'close':
        user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)

    return _window_state(user32, hwnd)