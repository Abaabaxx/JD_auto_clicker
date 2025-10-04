# 导入 time 模块，用于添加延时
import time
# 导入 datetime 和 timedelta 用于处理和计算时间
from datetime import datetime, timedelta

# 从一个名为 DrissionPage 的库中导入 ChromiumPage 类
# DrissionPage 是一个新兴的、强大的Python浏览器自动化工具，可以看作是Selenium的升级版
from DrissionPage import ChromiumPage

# --- 配置区 ---
# 目标抢购页面URL
TARGET_URL = 'https://item.jd.com/100193804435.html'

# 找到最终按钮后，持续点击的总时长（分钟）
CLICK_DURATION_MINUTES = 10

# 等待最终确认按钮出现的最长超时时间（秒）
# 脚本启动后会一直等待，直到超时或按钮出现
FINAL_BUTTON_WAIT_TIMEOUT_SECONDS = 180  # 3分钟

# --- 脚本主要逻辑开始 ---

# 1. 初始化并打开页面
print("--- 脚本启动 ---")
driver = ChromiumPage()
driver.get(TARGET_URL)
print(f"已打开目标页面: {TARGET_URL}")
print("\n请您现在手动操作浏览器，完成所有前置步骤。")
print("脚本正在后台等待最终确认按钮的出现...")

# 2. 等待并定位最终的确认按钮
# 移除了所有自动点击的准备步骤，直接进入等待阶段
final_button = None
try:
    # 这是脚本的核心任务：等待ID为 'qualification_0' 的元素在页面上可见
    final_button = driver.wait.ele_displayed('#qualification_0', timeout=FINAL_BUTTON_WAIT_TIMEOUT_SECONDS)
except Exception as e:
    print(f"\n在等待最终确认按钮时出错或超时: {e}")

# 3. 如果找到最终按钮，则开始持续点击
if final_button:
    print("\n已成功捕捉到最终确认按钮！现在由脚本接管，开始高频点击...")

    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=CLICK_DURATION_MINUTES)
    
    print(f"当前时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"将持续点击 {CLICK_DURATION_MINUTES} 分钟，直到: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    click_count = 0
    # 核心点击循环
    while datetime.now() < end_time:
        try:
            final_button.click()
            click_count += 1
        except Exception:
            # 忽略点击过程中的单次错误，继续循环
            pass

    total_duration = (datetime.now() - start_time).total_seconds()
    print(f"\n点击阶段结束。")
    print(f"总时长: {total_duration:.2f} 秒，总共尝试点击 {click_count} 次。")

else:
    print(f"\n错误：在 {FINAL_BUTTON_WAIT_TIMEOUT_SECONDS} 秒的等待时间内，未能捕捉到最终确认按钮！")

# 4. 结束并关闭浏览器
driver.quit()
print("所有指定操作已完成！")