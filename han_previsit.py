import random
import time
import undetected_chromedriver as uc

def han_previsit(site_list, random_visit):
    print(f"🚀 브라우저 실행 중... 무작위 {random_visit}개 사이트 방문")
    options = uc.ChromeOptions()
    options.add_argument('--remote-debugging-port=9222')  # ✅ PID 추적용 필수 옵션
    options.add_argument("--disable-blink-features=AutomationControlled")

    prefs = {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
        "safebrowsing.enabled": False
    }
    options.add_experimental_option("prefs", prefs)

    driver = uc.Chrome(options=options)
    try:
        driver.set_window_size(800,820)
    except Exception as e:
        print(f"⚠️ 브라우저 크기 설정 실패: {e}")

    random_sites = random.sample(site_list, random_visit)
    for idx, site in enumerate(random_sites):
        print(f"🔗 [{idx+1}] 방문 중: {site}")
        driver.get(site)
        time.sleep(2)

    return driver
