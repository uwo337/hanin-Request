import psutil
import han_global
import undetected_chromedriver as uc
import os

def cleanup_chromedriver():
    pass  # ⚠️ 자동 호출 금지: requester.py와 드라이버 공유 중이므로 강제 종료는 위험함

    # chromedriver 프로세스 찾기
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] and 'chromedriver' in proc.info['name'].lower():
            try:
                chromedriver_pid = proc.info['pid']
                # print(f"[cleanup_chromedriver] Killing chromedriver (PID: {chromedriver_pid})")

                # chromedriver 가 따이워진 chrome 프로세스 죽이기
                for child in proc.children(recursive=True):
                    print(f"[cleanup_chromedriver] Killing child chrome (PID: {child.pid})")
                    child.kill()
                    killed_count += 1

                proc.kill()
                killed_count += 1

            except psutil.NoSuchProcess:
                pass

    if killed_count == 0:
        print("[cleanup_chromedriver] No running chromedriver/chrome processes found.")
    else:
        print(f"[cleanup_chromedriver] Killed {killed_count} chromedriver + child chrome process(es).")

    # ✅ 세션 포더 삭제
    session_dir = "C:/Temp/DYSession"
    if os.path.exists(session_dir):
        try:
            print(f"[cleanup_chromedriver] Removing session folder: {session_dir}")
            shutil.rmtree(session_dir)
        except Exception as e:
            print(f"[cleanup_chromedriver] Failed to remove {session_dir}: {e}")

import json
import os

def send_to_pipe(current_url, target_url):
    pipe_name = r'\\.\pipe\HanAutobotPipe'
    payload = {
        "current_url": current_url,
        "target_url": target_url
    }
    message = json.dumps(payload)

    try:
        with open(pipe_name, 'w') as pipe:
            pipe.write(message + '\n')  # 수신 측은 readline()으로 처리
        print("[PIPE] HanAutobotPipe에 전송 성공")
    except Exception as e:
        print(f"[PIPE] 전송 실패: {e}")
        
        
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
from han_env_load import NETWORK_DELAY, user_id, user_pw, login_url

def han_login(driver):
    driver.get(login_url)
    time.sleep(NETWORK_DELAY)
    driver.find_element(By.ID, "mb_id").send_keys(user_id)
    driver.find_element(By.ID, "mb_pw").send_keys(user_pw)
    driver.find_element(By.XPATH, "//img[contains(@src, 'submit_button.gif')]/ancestor::a").click() 
    time.sleep(NETWORK_DELAY)
    
def get_real_pid(driver):
    port = 9222
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        if proc.info['name'].lower() == 'chrome.exe':
            cmdline = ' '.join(proc.info.get('cmdline') or [])
            if f'--remote-debugging-port={port}' in cmdline:
                han_global.real_pid = proc.info['pid']
                # print(f"[✅ real_pid 설정됨] = {han_global.real_pid}")
                return
    raise RuntimeError("❌ 드라이버 PID를 찾지 못함")