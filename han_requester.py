from han_previsit import han_previsit
from han_requester_gui import HaninRequesterGUI
from han_make_httpd import start_flask_background, set_browser_context
from han_type_address import type_address
from han_util import han_login, cleanup_chromedriver, get_real_pid
from han_env_load import config
from han_global import pending_url
from PySide6.QtWidgets import QApplication
import json
import threading
import sys

def main():
    # cleanup_chromedriver()
    site_list = json.loads(config.get("previsit", "site_list_json"))
    random_visit = config.getint("previsit", "random_visit")
    driver = han_previsit(site_list=site_list, random_visit=random_visit)
    get_real_pid(driver)
    han_login(driver)
    # FLASK 서버 백그라운드 실행
    start_flask_background()

    # 주소창 입력 쓰레드 시작
    threading.Thread(target=type_address, args=(pending_url,), daemon=True).start()

    app = QApplication(sys.argv)
    gui = HaninRequesterGUI(driver, None)
    driver.get("http://localhost:8765/bbs1")

    # 브라우저 컨텍스트를 서버에 전달
    set_browser_context(driver, driver.current_window_handle, gui)

    gui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
