# han_make_httpd.py (개선된 버전)

from flask import Flask, request, send_file, redirect
import threading
from threading import Thread

app = Flask(__name__)

# 현재 스크립트와 같은 폴더에 HTML 파일이 있다고 가정
BBS1_HTML = 'han_board_table.html'
BBS2_HTML = 'han_board_table2.html'

# === 전역 driver/context 등록용 ===
external_driver = None
main_handle = None
main_gui = None
current_target_url = None

# === HTML 제공 ===
@app.route("/bbs1")
def serve_bbs1():
    global current_target_url
    current_target_url = "http://localhost:8765/bbs1"
    return send_file(BBS1_HTML)

@app.route("/bbs2")
def serve_bbs2():
    global current_target_url
    current_target_url = "http://localhost:8765/bbs2"
    return send_file(BBS2_HTML)

# === 새로운 방법: 직접 리다이렉션 엔드포인트 ===
@app.route("/goto/<path:target_url>")
def goto_url(target_url):
    """URL을 받아서 직접 리다이렉션"""
    try:
        if external_driver and main_handle:
            external_driver.switch_to.window(main_handle)
            
            # boadisk.com URL만 차단하고 나머지는 허용
            if "boadisk.com" in target_url:
                print(f"[FLASK] boadisk.com URL 차단됨: {target_url}")
                return {"status": "blocked", "message": "boadisk.com URL is blocked"}
            else:
                external_driver.get(target_url)  # ← 다른 URL은 정상 동작
                return {"status": "success", "redirected_to": target_url}
        else:
            return {"status": "error", "message": "Driver not available"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# === URL 클릭 감지 (기존 방식도 유지) ===
@app.route("/click", methods=["POST"])
def receive_click():
    data = request.get_json()
    url = data.get("url")
    
    try:
        if external_driver and main_handle:
            external_driver.switch_to.window(main_handle)
            
            # boadisk.com URL만 차단하고 나머지는 허용
            if "boadisk.com" in url:
                print(f"[FLASK] boadisk.com URL 차단됨: {url}")
                return {"status": "blocked", "message": "boadisk.com URL is blocked"}
            else:
                external_driver.get(url)  # ← 다른 URL은 정상 동작
                print(f"[FLASK] 직접 이동 완료: {url}")
        else:
            print("[FLASK] driver 또는 핸들이 아직 설정되지 않음")
    except Exception as e:
        print(f"[FLASK] driver 처리 중 오류: {e}")

    return {"status": "ok"}

# === 새로운 방법: POST로 URL 전달받아 이동 ===
@app.route("/navigate", methods=["POST"])
def navigate_to_url():
    """POST로 URL을 받아서 브라우저를 해당 URL로 이동"""
    data = request.get_json()
    target_url = data.get("target_url")
    
    if not target_url:
        return {"status": "error", "message": "target_url is required"}
    
    try:
        if external_driver and main_handle:
            external_driver.switch_to.window(main_handle)
            
            # boadisk.com URL만 차단하고 나머지는 허용
            if "boadisk.com" in target_url:
                print(f"[FLASK] boadisk.com URL 차단됨: {target_url}")
                return {"status": "blocked", "message": "boadisk.com URL is blocked"}
            else:
                external_driver.get(target_url)  # ← 다른 URL은 정상 동작
                print(f"[FLASK] navigate 완료: {target_url}")
                return {"status": "success", "target_url": target_url}
        else:
            return {"status": "error", "message": "Driver not available"}
    except Exception as e:
        print(f"[FLASK] navigate 실패: {e}")
        return {"status": "error", "message": str(e)}

# === 외부에서 driver/context 연결 함수 ===
def set_browser_context(driver, handle, gui):
    global external_driver, main_handle, main_gui
    external_driver = driver
    main_handle = handle
    main_gui = gui

# === 서버 실행 함수 ===
def run_http_server():
    app.run(host="127.0.0.1", port=8765)

# === 백그라운드 실행 ===
def start_flask_background():
    thread = threading.Thread(target=run_http_server, daemon=True)
    thread.start()