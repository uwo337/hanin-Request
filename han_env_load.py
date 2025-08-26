import configparser

# ini 파일 경로
INI_FILE = "han_env.ini"

# ConfigParser 생성 및 읽기
config = configparser.ConfigParser()
config.read(INI_FILE, encoding="utf-8")

# 전역 변수 선언
user_id = config.get("login_env", "user_id")
user_pw = config.get("login_env", "user_pw")
login_url = config.get("login_env", "login_url")

ffmpegPath = config.get("folder", "ffmpeg_path")
downFolder = config.get("folder", "downFolder")
webDefaultDown = config.get("folder", "webDefaultDown")

NETWORK_DELAY = config.getint("env", "network_delay")
MAX_CONCURRENCY = config.getint("env", "concurrency")
concurrency = 0
real_pid = 0

video_ext = [ext.strip() for ext in config.get("env", "video_ext").split(",")]
subtitle_ext = [ext.strip() for ext in config.get("env", "subtitle_ext").split(",")]
image_ext = [ext.strip() for ext in config.get("env", "image_ext").split(",")]
skip_quality = [ext.strip() for ext in config.get("env", "skip_quality").split(",")]


bbs1_url = config.get("bbs", "bbs1_url")
bbs2_url = config.get("bbs", "bbs2_url")
