# han_url_navigator.py - 안정적인 URL 이동 유틸리티

import time
import requests
from selenium.common.exceptions import WebDriverException
import threading

class URLNavigator:
    def __init__(self, driver, main_handle=None):
        self.driver = driver
        self.main_handle = main_handle or driver.current_window_handle
        
    def navigate_to_url(self, target_url, method="auto"):
        """
        안정적인 URL 이동 메서드
        method: "selenium", "javascript", "flask", "auto"
        """
        methods = {
            "selenium": self._navigate_selenium,
            "javascript": self._navigate_javascript, 
            "flask": self._navigate_flask,
        }
        
        if method == "auto":
            # 순서대로 시도
            for method_name in ["selenium", "javascript", "flask"]:
                if self._try_method(methods[method_name], target_url):
                    return True
            return False
        else:
            return self._try_method(methods.get(method), target_url)
    
    def _try_method(self, method_func, target_url):
        """메서드 시도하고 성공/실패 반환"""
        try:
            method_func(target_url)
            print(f"[✅ URL 이동 성공] {target_url}")
            return True
        except Exception as e:
            print(f"[❌ URL 이동 실패] {e}")
            return False
    
    def _navigate_selenium(self, target_url):
        """방법 1: Selenium 직접 get() 사용"""
        self.driver.switch_to.window(self.main_handle)
        time.sleep(0.3)
        self.driver.get(target_url)
        time.sleep(0.5)
    
    def _navigate_javascript(self, target_url):
        """방법 2: JavaScript location.href 사용"""
        self.driver.switch_to.window(self.main_handle)
        time.sleep(0.3)
        self.driver.execute_script(f"window.location.href = '{target_url}';")
        time.sleep(0.5)
    
    def _navigate_flask(self, target_url):
        """방법 3: Flask 서버를 통한 이동"""
        response = requests.post("http://localhost:8765/navigate", 
                               json={"target_url": target_url}, 
                               timeout=5)
        if response.status_code != 200:
            raise Exception(f"Flask navigation failed: {response.text}")
    
    def navigate_async(self, target_url, method="auto"):
        """비동기 URL 이동"""
        def async_navigate():
            self.navigate_to_url(target_url, method)
        
        thread = threading.Thread(target=async_navigate, daemon=True)
        thread.start()
        return thread

# === 기존 코드에서 사용하는 방법 ===
def safe_navigate(driver, target_url, main_handle=None):
    """기존 코드에서 쉽게 사용할 수 있는 함수"""
    navigator = URLNavigator(driver, main_handle)
    return navigator.navigate_to_url(target_url)

def async_navigate(driver, target_url, main_handle=None):
    """비동기 이동 함수"""
    navigator = URLNavigator(driver, main_handle)
    return navigator.navigate_async(target_url)