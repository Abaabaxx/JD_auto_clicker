# 导入 time 模块，用于添加延时
import time
# 导入 datetime 和 timedelta 用于处理和计算时间
from datetime import datetime, timedelta

# 从 DrissionPage 库中导入 ChromiumPage 和 ChromiumOptions
from DrissionPage import ChromiumPage, ChromiumOptions

# --- 配置区 ---
# 浏览器远程调试端口，必须与您启动浏览器时设置的端口号一致
REMOTE_DEBUGGING_PORT = 9222

# 找到最终按钮后，持续点击的总时长（分钟）
CLICK_DURATION_MINUTES = 10

# 等待最终确认按钮出现的最长超时时间（秒）
FINAL_BUTTON_WAIT_TIMEOUT_SECONDS = 180  # 3分钟

# --- 脚本主要逻辑开始 ---

# 1. 连接到已存在的浏览器实例
print("--- 脚本启动 ---")
print(f"正在尝试连接到运行在端口 {REMOTE_DEBUGGING_PORT} 上的浏览器...")
try:
    # 使用 ChromiumOptions 来配置连接地址
    co = ChromiumOptions().set_address(f'127.0.0.1:{REMOTE_DEBUGGING_PORT}')
    # 创建页面对象并连接到指定地址的浏览器
    driver = ChromiumPage(addr_or_opts=co)
except Exception as e:
    print(f"连接浏览器失败！请确保您已完全关闭浏览器，然后通过修改后的快捷方式启动。")
    print(f"错误详情: {e}")
    exit()

print("连接成功！")

# 2. 获取并控制第一个标签页
tabs_list = driver.get_tabs()

if not tabs_list:
    print("错误：浏览器中没有打开任何标签页！")
    exit()

print(f"浏览器中共有 {len(tabs_list)} 个标签页。")
# 获取第一个标签页对象
tab = tabs_list[0]
# 之前的 .activate() 方法是多余且错误的，已移除。
# 获取到 tab 对象后，后续操作会自动在此标签页上执行。
print(f"已成功接管第一个标签页，URL: {tab.url}")

print("\n请您现在手动操作第一个标签页，完成所有前置步骤。")
print("脚本正在后台等待最终确认按钮的出现...")

# 3. 在指定的标签页(tab)上等待并定位最终的确认按钮
final_button = None
try:
    final_button = tab.wait.ele_displayed('#qualification_0', timeout=FINAL_BUTTON_WAIT_TIMEOUT_SECONDS)
except Exception as e:
    print(f"\n在等待最终确认按钮时出错或超时: {e}")

# 4. 如果找到最终按钮，则开始持续点击
if final_button:
    print("\n已成功捕捉到最终确认按钮！现在由脚本接管，开始高频点击...")

    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=CLICK_DURATION_MINUTES)
    
    print(f"当前时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"将持续点击 {CLICK_DURATION_MINUTES} 分钟，直到: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    click_count = 0
    while datetime.now() < end_time:
        try:
            final_button.click()
            click_count += 1
        except Exception:
            pass

    total_duration = (datetime.now() - start_time).total_seconds()
    print(f"\n点击阶段结束。")
    print(f"总时长: {total_duration:.2f} 秒，总共尝试点击 {click_count} 次。")

else:
    print(f"\n错误：在 {FINAL_BUTTON_WAIT_TIMEOUT_SECONDS} 秒的等待时间内，未能捕捉到最终确认按钮！")

# 5. 结束脚本，但保持浏览器打开
print("所有指定操作已完成！脚本退出，浏览器将保持打开状态。")