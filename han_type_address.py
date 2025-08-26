from pywinauto import Desktop, Application
from pywinauto.keyboard import send_keys
import threading
import time
import keyboard
import han_global

def type_address(pending_url_ref):
    if not han_global.real_pid:
        raise RuntimeError("❌ real_pid가 설정되지 않았습니다")

    app_ui = Application(backend='uia').connect(process=han_global.real_pid)
    win = app_ui.top_window()

    def watcher():
        while True:
            if pending_url_ref[0]:
                win.set_focus()
                keyboard.send('alt+d'); time.sleep(0.05)
                keyboard.send('ctrl+a'); time.sleep(0.05)
                keyboard.write(pending_url_ref[0])
                time.sleep(0.1)
                send_keys('{ENTER}')
                print(f"[✅ 주소 입력 완료] {pending_url_ref[0]}")
                pending_url_ref[0] = None
            time.sleep(0.3)

    threading.Thread(target=watcher, daemon=True).start()