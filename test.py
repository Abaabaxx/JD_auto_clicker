# 导入 time 模块，用于添加延时
import time
# 导入 datetime 和 timedelta 用于处理和计算时间
from datetime import datetime, timedelta

# 从一个名为 DrissionPage 的库中导入 ChromiumPage 类
# DrissionPage 是一个新兴的、强大的Python浏览器自动化工具，可以看作是Selenium的升级版
from DrissionPage import ChromiumPage
import multiprocessing # 导入多进程模块

def run_task(task_config):
    """
    执行一次完整的、独立的抢购任务。
    这个函数包含了从启动到结束的所有逻辑。
    """
    # --- 从配置中解包参数 ---
    target_url = task_config['url']
    target_province = task_config['province']
    
    time_config = task_config['time']
    target_hour = time_config['hour']
    target_minute = time_config['minute']
    warmup_minutes = time_config['warmup_minutes']
    click_start_seconds = time_config['click_start_seconds']
    click_until_minutes_after = time_config['click_until_minutes_after']

    # --- 阶段一：待命 ---
    now = datetime.now()
    target_time = now.replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
    if now > target_time:
        target_time += timedelta(days=1)
    
    warmup_start_time = target_time - timedelta(minutes=warmup_minutes)
    final_click_start_time = target_time - timedelta(seconds=click_start_seconds)
    final_click_end_time = target_time + timedelta(minutes=click_until_minutes_after)

    print(f"[任务: {target_province}] 当前时间: {now.strftime('%H:%M:%S')}, 目标: {target_time.strftime('%H:%M:%S')}")

    sleep_duration = (warmup_start_time - now).total_seconds()
    if sleep_duration > 0:
        print(f"[任务: {target_province}] 进入待命，休眠 {sleep_duration:.2f} 秒...")
        time.sleep(sleep_duration)
    
    # --- 预热阶段 ---
    print(f"[任务: {target_province}] 预热开始...")
    driver = ChromiumPage()
    driver.get(target_url)

    if not driver.wait.ele_displayed('#crumb-wrap', timeout=10):
        print(f"[任务: {target_province}] 错误：页面加载超时！")
        driver.quit()
        return

    stock_address_area = driver.ele('css:.stock-address', timeout=10)
    if stock_address_area:
        stock_address_area.click()
    else:
        print(f"[任务: {target_province}] 错误：未找到地址区域！")
        driver.quit()
        return

    address_list_active = driver.wait.ele_displayed('css:#area-2024.ui-area-hover', timeout=10)
    if address_list_active:
        province_link = driver.ele(f"xpath://a[contains(., '{target_province}')]")
        if province_link:
            province_link.click()
            print(f"[任务: {target_province}] 已成功选择 '{target_province}'。")
        else:
            print(f"[任务: {target_province}] 错误：未找到省份 '{target_province}'！")
            driver.quit()
            return
    else:
        print(f"[任务: {target_province}] 错误：地址选择列表未出现！")
        driver.quit()
        return
        
    claim_buttons = driver.eles('css:.pay-right-text', timeout=10)
    clicked_claim = False
    for button in claim_buttons:
        if button.states.is_displayed:
            button.click()
            clicked_claim = True
            break
    
    if not clicked_claim:
        print(f"[任务: {target_province}] 错误：未找到可见的【立即领取】按钮！")
        driver.quit()
        return
    
    final_button = driver.wait.ele_displayed('#qualification_0', timeout=10)
    if not final_button:
        print(f"[任务: {target_province}] 错误：未找到最终确认按钮！")
        driver.quit()
        return
        
    print(f"[任务: {target_province}] 准备就绪，等待攻击时间...")
    
    # --- 攻击等待 ---
    now = datetime.now()
    sleep_duration = (final_click_start_time - now).total_seconds()
    if sleep_duration > 0:
        time.sleep(sleep_duration)

    # --- 攻击阶段 ---
    print(f"[任务: {target_province}] 攻击开始！时间: {datetime.now().strftime('%H:%M:%S.%f')}")
    click_count = 0
    while datetime.now() < final_click_end_time:
        try:
            final_button.click()
            click_count += 1
        except:
            pass
            
    print(f"[任务: {target_province}] 攻击结束。总共点击 {click_count} 次。")
    driver.quit()


if __name__ == "__main__":
    # --- 总任务配置区 ---
    # 在这里添加或修改您想抢的所有任务
    tasks = [
        {
            'url': 'https://item.jd.com/100193804435.html',
            'province': '山东',
            'time': {
                'hour': 9, 'minute': 0,
                'warmup_minutes': 2,
                'click_start_seconds': 20,
                'click_until_minutes_after': 3
            }
        },
        {
            'url': 'https://item.jd.com/100193804435.html',
            'province': '福建',
            'time': {
                'hour': 9, 'minute': 0,
                'warmup_minutes': 2,
                'click_start_seconds': 20,
                'click_until_minutes_after': 3
            }
        },
        # 您可以在这里添加更多任务...
        # {
        #     'url': '另一个商品的URL',
        #     'province': '广东',
        #     'time': { ... }
        # },
    ]

    print(f"检测到 {len(tasks)} 个任务，准备启动...")
    
    processes = []
    # 为每个任务创建一个独立的进程
    for task_config in tasks:
        p = multiprocessing.Process(target=run_task, args=(task_config,))
        processes.append(p)
        p.start() # 启动进程

    # 等待所有进程执行完毕
    for p in processes:
        p.join()

    print("所有任务已执行完毕。")