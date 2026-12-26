
import ctypes
from ctypes import wintypes

from PySide6.QtCore import QAbstractNativeEventFilter, Signal, QObject


user32 = ctypes.WinDLL("user32", use_last_error=True)

WM_HOTKEY = 0x0312

MOD_ALT = 0x0001
MOD_NOREPEAT = 0x4000

VK_M = 0x4D
VK_B = 0x42
VK_N = 0x4E

HOTKEY_CAPTURE_ID = 1
HOTKEY_TOGGLE_ID = 2
HOTKEY_MEDIUM_ID = 3


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt_x", wintypes.LONG),
        ("pt_y", wintypes.LONG),
    ]


class HotkeyFilter(QAbstractNativeEventFilter):

    def __init__(
        self,
        capture_callback,
        toggle_callback,
        medium_callback,
    ):
        super().__init__()

        self.capture_callback = capture_callback
        self.toggle_callback = toggle_callback
        self.medium_callback = medium_callback

    def nativeEventFilter(self, event_type, message):
        if event_type in (
            b"windows_generic_MSG",
            b"windows_dispatcher_MSG",
        ):
            msg = MSG.from_address(int(message))

            if msg.message == WM_HOTKEY:

                if msg.wParam == HOTKEY_CAPTURE_ID:
                    self.capture_callback()
                    return True, 0

                if msg.wParam == HOTKEY_TOGGLE_ID:
                    self.toggle_callback()
                    return True, 0

                if msg.wParam == HOTKEY_MEDIUM_ID:
                    self.medium_callback()
                    return True, 0

        return False, 0


class GlobalHotkey(QObject):

    capture_requested = Signal()
    toggle_requested = Signal()
    medium_capture_requested = Signal()

    def __init__(self, application):
        super().__init__()

        self.application = application

        self.event_filter = HotkeyFilter(
            self.capture_requested.emit,
            self.toggle_requested.emit,
            self.medium_capture_requested.emit,
        )

        self.registered_ids = []

    def register(self):
        if self.registered_ids:
            return

        hotkeys = [
            (HOTKEY_CAPTURE_ID, VK_M, "Alt + M"),
            (HOTKEY_TOGGLE_ID, VK_B, "Alt + B"),
            (HOTKEY_MEDIUM_ID, VK_N, "Alt + N"),
        ]

        try:
            for hotkey_id, virtual_key, name in hotkeys:

                ctypes.set_last_error(0)

                result = user32.RegisterHotKey(
                    None,
                    hotkey_id,
                    MOD_ALT | MOD_NOREPEAT,
                    virtual_key,
                )

                if not result:
                    error_code = ctypes.get_last_error()

                    raise RuntimeError(
                        f"Не удалось зарегистрировать {name}. "
                        f"Код ошибки Windows: {error_code}."
                    )

                self.registered_ids.append(hotkey_id)

            self.application.installNativeEventFilter(
                self.event_filter
            )

        except Exception:
            self.unregister()
            raise

    def unregister(self):
        if self.registered_ids:
            self.application.removeNativeEventFilter(
                self.event_filter
            )

        for hotkey_id in self.registered_ids:
            user32.UnregisterHotKey(None, hotkey_id)

        self.registered_ids.clear()
