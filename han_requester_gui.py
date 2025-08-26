# han_requester_gui.py (최종 개선 버전)

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import Qt
import sys
import time
import random
import threading
import han_global
from han_env_load import webDefaultDown, bbs1_url, bbs2_url
import win32gui
import win32process
import win32con

BBS1_URL = "http://localhost:8765/bbs1"
BBS2_URL = "http://localhost:8765/bbs2"

def focus_chrome_by_pid(driver_pid):
    def enum_handler(hwnd, _):
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            if pid == driver_pid:
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
        except:
            pass
    win32gui.EnumWindows(enum_handler, None)

class HaninRequesterGUI(QWidget):
    def __init__(self, driver, main_gui):
        super().__init__()
        self.driver = driver
        self.main_gui = main_gui
        self.main_driver_handle = driver.current_window_handle
        self.target_url = bbs1_url

        print(f"[TEST] main_driver_handle: {self.main_driver_handle}")

        self.setWindowTitle("Hanin Requester")
        self.setFixedSize(200, 180)
        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        screen_geometry = QApplication.primaryScreen().geometry()
        x_pos = 530
        y_pos = screen_geometry.height() - self.height() - 78
        self.move(x_pos, y_pos)

        layout = QVBoxLayout()

        self.btn_go = QPushButton("Go")
        self.btn_go.setFixedHeight(40)
        self.btn_go.setStyleSheet("background-color: green; color: white; font-size: 18px; font-weight: bold;")
        self.btn_go.setAutoDefault(False)
        self.btn_go.setDefault(False)
        self.btn_go.clicked.connect(self.on_go)

        self.btn_bbs1 = QPushButton("무소의 뿔처럼")
        self.btn_bbs1.setFixedHeight(35)
        self.btn_bbs1.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.btn_bbs1.clicked.connect(lambda: self.load_board(BBS1_URL, bbs1_url, "#DDDDDD"))

        self.btn_bbs2 = QPushButton("스위트 하트")
        self.btn_bbs2.setFixedHeight(35)
        self.btn_bbs2.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.btn_bbs2.clicked.connect(lambda: self.load_board(BBS2_URL, bbs2_url, "#CCFFCC"))

        layout.addWidget(self.btn_go)
        layout.addWidget(self.btn_bbs1)
        layout.addWidget(self.btn_bbs2)

        self.setLayout(layout)

    def safe_navigate_to_url(self, target_url):
        """안정적인 URL 이동 - 여러 방법 시도"""
        methods = [
            ("Selenium direct", self._navigate_selenium),
            ("JavaScript", self._navigate_javascript),
            ("Chrome DevTools", self._navigate_devtools)
        ]
        
        for method_name, method_func in methods:
            try:
                print(f"[시도] {method_name} 방식으로 {target_url} 이동")
                method_func(target_url)
                # print(f"[✅ 성공] {method_name} 방식으로 이동 완료")
                return True
            except Exception as e:
                print(f"[❌ 실패] {method_name} 방식 실패: {e}")
                continue
        
        print(f"[❌ 모든 방법 실패] {target_url} 이동 불가")
        return False

    def _navigate_selenium(self, target_url):
        """방법 1: Selenium 직접 get() 사용"""
        self.driver.switch_to.window(self.main_driver_handle)
        time.sleep(0.3)
        self.driver.get(target_url)
        time.sleep(0.8)

    def _navigate_javascript(self, target_url):
        """방법 2: JavaScript location.href 사용"""
        self.driver.switch_to.window(self.main_driver_handle)
        time.sleep(0.3)
        self.driver.execute_script(f"window.location.href = '{target_url}';")
        time.sleep(0.8)

    def _navigate_devtools(self, target_url):
        """방법 3: Chrome DevTools Protocol 사용"""
        self.driver.switch_to.window(self.main_driver_handle)
        time.sleep(0.3)
        # Chrome DevTools 명령 실행
        self.driver.execute_cdp_cmd('Page.navigate', {'url': target_url})
        time.sleep(0.8)

    def on_go(self):
        """Go 버튼 클릭 시 실행"""
        from han_util import send_to_pipe
        
        try:
            current_url = self.driver.execute_script("return window.location.href")
        except Exception as e:
            print(f"[Requester GUI] 현재 URL 추출 실패: {e}")
            current_url = self.driver.current_url
            
        send_to_pipe(current_url, self.target_url)
        # print(f"[DEBUG] 안전한 navigate 방식 → target_url: {self.target_url}")
        
        # boadisk.com URL 차단
        if "boadisk.com" in self.target_url:
            print(f"[BLOCKED] boadisk.com URL 차단됨: {self.target_url}")
            return

        # 안전한 URL 이동 시도
        success = self.safe_navigate_to_url(self.target_url)
        
        if success:
            # 크롬 포커스
            try:
                chrome_pid = self.driver.service.process.pid
                focus_chrome_by_pid(chrome_pid)
            except Exception as e:
                print(f"[ERROR] 드라이버 포커스 이동 실패: {e}")
        else:
            print("[ERROR] 모든 이동 방법이 실패했습니다.")

    def load_board(self, view_url, target_url, color):
        """게시판 로드"""
        self.target_url = target_url
        self.setStyleSheet(f"background-color: {color};")

        try:
            self.driver.switch_to.window(self.main_driver_handle)
            time.sleep(random.uniform(0.5, 1.0))
            self.driver.get(view_url)
            # print(f"[Requester GUI] 게시판 로드 완료: {view_url}")
        except Exception as e:
            print(f"[Requester GUI] 게시판 로드 실패: {e}")