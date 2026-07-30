# 导入 time 模块，用于添加延时
import time
import threading
from datetime import datetime, timedelta

# 从 DrissionPage 库中导入 ChromiumPage 和 ChromiumOptions
from DrissionPage import ChromiumPage, ChromiumOptions

# --- 配置区 ---
# 浏览器远程调试端口，必须与您启动浏览器时设置的端口号一致
REMOTE_DEBUGGING_PORT = 9222

# 【新增】目标URL识别符：脚本会控制所有URL中包含这段文字的标签页
# 请确保这个字符串是您目标网址中独有的一部分
TARGET_URL_IDENTIFIER = 'item.jd.com/100193804435.html'

# 找到最终按钮后，持续点击的总时长（分钟）
CLICK_DURATION_MINUTES = 240

# 等待最终确认按钮出现的最长超时时间（秒）
FINAL_BUTTON_WAIT_TIMEOUT_SECONDS = 180  # 3分钟

# --- 核心工作函数：每个线程(员工)执行的任务 ---
def process_tab(tab, tab_index: int):
    """
    这个函数负责处理单个标签页的逻辑。
    :param tab: DrissionPage的标签页对象
    :param tab_index: 标签页的序号，用于打印日志
    """
    print(f"[标签页 {tab_index}] 已接管 (URL: ...{tab.url[-30:]})，正在此页面等待最终确认按钮...")

    final_button = None
    try:
        # 在当前标签页上等待按钮出现
        final_button = tab.wait.ele_displayed('#qualification_0', timeout=FINAL_BUTTON_WAIT_TIMEOUT_SECONDS)
    except Exception as e:
        print(f"[标签页 {tab_index}] 等待按钮时出错或超时: {e}")

    if final_button:
        print(f"[标签页 {tab_index}] 成功捕捉到按钮！开始高频点击...")

        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=CLICK_DURATION_MINUTES)
        
        print(f"[标签页 {tab_index}] 开始时间: {start_time.strftime('%H:%M:%S')}  将持续点击直到: {end_time.strftime('%H:%M:%S')}")
        
        click_count = 0
        while datetime.now() < end_time:
            try:
                final_button.click()
                click_count += 1
            except Exception:
                pass  # 忽略单次点击错误

        total_duration = (datetime.now() - start_time).total_seconds()
        print(f"\n[标签页 {tab_index}] 点击阶段结束。总时长: {total_duration:.2f} 秒，总点击 {click_count} 次。")

        # 处理收货后验证SN码的提示页面
        try:
            sn_prompt = tab.wait.ele(text="知道了", timeout=3)
            if sn_prompt:
                sn_prompt.click()
                print(f"[标签页 {tab_index}] 已自动处理SN码验证提示。")
        except Exception:
            pass
    else:
        print(f"\n[标签页 {tab_index}] 在 {FINAL_BUTTON_WAIT_TIMEOUT_SECONDS} 秒内未能捕捉到按钮！")

# --- 主程序入口 ---
if __name__ == "__main__":
    # 1. 连接到已存在的浏览器实例
    print("--- 脚本启动 ---")
    print(f"正在尝试连接到运行在端口 {REMOTE_DEBUGGING_PORT} 上的浏览器...")
    try:
        co = ChromiumOptions().set_address(f'127.0.0.1:{REMOTE_DEBUGGING_PORT}')
        driver = ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"连接浏览器失败！请确保您已完全关闭浏览器，然后通过修改后的快捷方式启动。")
        print(f"错误详情: {e}")
        exit()
    
    print("连接成功！")

    # 2. 筛选出所有需要控制的目标标签页
    all_tabs = driver.get_tabs()
    target_tabs = []
    for t in all_tabs:
        if TARGET_URL_IDENTIFIER in t.url:
            target_tabs.append(t)

    if not target_tabs:
        print(f"错误：在浏览器中没有找到任何 URL 包含 '{TARGET_URL_IDENTIFIER}' 的标签页！")
        print("请确认您已手动打开了目标网页。")
        exit()

    print(f"已找到 {len(target_tabs)} 个目标标签页，准备为每个页面分配一个独立的点击任务...")
    print("-" * 40)

    # 3. 为每个目标标签页创建并启动一个独立的线程
    threads = []
    for i, tab_to_process in enumerate(target_tabs):
        # 创建一个线程，指定它的工作任务是 process_tab 函数，并把标签页对象和序号传给它
        thread = threading.Thread(target=process_tab, args=(tab_to_process, i + 1))
        threads.append(thread)
        thread.start()  # 启动线程，开始并行工作

    # 4. 等待所有线程执行完毕
    for thread in threads:
        thread.join()

    print("-" * 40)
    print("所有标签页的任务都已执行完毕！脚本退出，浏览器将保持打开状态。")
    