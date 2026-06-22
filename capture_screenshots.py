"""截取系统核心页面截图，保存到桌面 screenshots/ 文件夹"""
import os, time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
screenshot_dir = os.path.join(desktop, 'screenshots')
os.makedirs(screenshot_dir, exist_ok=True)

options = Options()
options.add_argument('--headless')
options.add_argument('--window-size=1400,900')
options.add_argument('--disable-gpu')
options.add_argument('--no-sandbox')

driver = None
try:
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
except Exception:
    try:
        driver = webdriver.Chrome(options=options)
    except Exception as e:
        print(f'Chrome not available: {e}')
        print('Please install Chrome browser or manually take screenshots')
        exit(1)

def login(username, password):
    driver.get('http://localhost:8000/login/')
    time.sleep(2)
    driver.find_element(By.NAME, 'username').send_keys(username)
    driver.find_element(By.NAME, 'password').send_keys(password)
    driver.find_element(By.TAG_NAME, 'button').click()
    time.sleep(2)

def capture(url, filename, wait_sec=3):
    driver.get(url)
    time.sleep(wait_sec)
    path = os.path.join(screenshot_dir, filename)
    driver.save_screenshot(path)
    print(f'  {filename}')

# 登录
login('admin', 'admin123')

# 截图
capture('http://localhost:8000/home/', '01_home_dashboard.png')
capture('http://localhost:8000/stats/', '02_data_stats.png')
capture('http://localhost:8000/books/', '03_book_borrow.png')
capture('http://localhost:8000/health/', '04_health_articles.png')
capture('http://localhost:8000/login/','05_login_page.png')

# 换老年用户
driver.get('http://localhost:8000/logout/')
time.sleep(1)
login('elder_li', 'pass123')
capture('http://localhost:8000/home/', '06_elderly_home.png')
capture('http://localhost:8000/api/therapy/page/', '07_therapy_page.png')

driver.quit()
print(f'\nScreenshots saved to: {screenshot_dir}')
print(f'Files: {len(os.listdir(screenshot_dir))}')
