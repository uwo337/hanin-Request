# han_global.py

# === 전역 queue ===
request_queue = []
process_queue = []
complete_queue = []
error_queue = []

# === 전역 함수 (초기에 None, main 쪽에서 설정) ===
update_gui = None
current_down = False
downloader_pid = None

# === 브라우저 주소창 입력 대기용 ===
pending_url = [None]
