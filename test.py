# 导入 time 模块，用于添加延时
import time
# 导入 datetime 和 timedelta 用于处理和计算时间
from datetime import datetime, timedelta

# 从一个名为 DrissionPage 的库中导入 ChromiumPage 类
# DrissionPage 是一个新兴的、强大的Python浏览器自动化工具，可以看作是Selenium的升级版
from DrissionPage import ChromiumPage

# --- 时间配置区 ---
# 目标时间（24小时制）
TARGET_HOUR = 22
TARGET_MINUTE = 8
TARGET_SECOND = 0

# 预热时间：提前多少分钟开始执行准备操作（打开浏览器、改地址等）
WARMUP_MINUTES = 2

# 攻击时间：提前多少秒开始最后的“高频点击”
CLICK_START_SECONDS_BEFORE_TARGET = 20

# --- 抢购参数配置 ---
# 从攻击开始时，一直点击到目标时间之后的N分钟
CLICK_UNTIL_MINUTES_AFTER_TARGET = 3

# --- 配置区 ---
# 在这里修改您想选择的目标省份、城市等
TARGET_PROVINCE = '山东'
# TARGET_CITY = '厦门' # 将来也可以用同样的方式添加城市

# --- 脚本主要逻辑开始 ---

# --- 阶段一：待命 ---
# 1. 计算所有关键时间点
now = datetime.now()
target_time = now.replace(hour=TARGET_HOUR, minute=TARGET_MINUTE, second=TARGET_SECOND, microsecond=0)

# 如果设定的目标时间今天已经过去，则目标自动设为明天
if now > target_time:
    print("目标时间已过，自动设置为明天同一时间。")
    target_time += timedelta(days=1)

warmup_start_time = target_time - timedelta(minutes=WARMUP_MINUTES)
final_click_start_time = target_time - timedelta(seconds=CLICK_START_SECONDS_BEFORE_TARGET)
# 新增：计算点击结束时间
final_click_end_time = target_time + timedelta(minutes=CLICK_UNTIL_MINUTES_AFTER_TARGET)

print(f"当前时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"任务目标时间: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"预热启动时间: {warmup_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"最终点击开始时间: {final_click_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"最终点击结束时间: {final_click_end_time.strftime('%Y-%m-%d %H:%M:%S')}") # 新增打印

# 2. 等待直到预热时间
sleep_duration_for_warmup = (warmup_start_time - now).total_seconds()
if sleep_duration_for_warmup > 0:
    print(f"脚本进入待命状态，将休眠 {sleep_duration_for_warmup:.2f} 秒，直到预热时间...")
    time.sleep(sleep_duration_for_warmup)

print("\n--- 预热阶段开始 ---")

# 1. 初始化浏览器对象
# 创建一个 ChromiumPage 实例，这会自动启动一个由程序控制的浏览器（如Chrome或Edge）
driver = ChromiumPage()

# 2. 打开指定的商品页面
# 使用 get() 方法访问一个具体的京东商品链接
driver.get('https://item.jd.com/100193804435.html')

# 等待 id 为 'crumb-wrap' 的元素在页面上可见，最长等10秒。这个crumb-wrap元素为导航栏的元素，一般不会有更换
print("页面加载中，等待面包屑导航栏出现...")
if driver.wait.ele_displayed('#crumb-wrap', timeout=10):
    print("页面加载成功！可以开始后续操作。")
else:
    print("错误：页面加载超时或未找到关键元素！")
    driver.quit() # 加载失败，直接退出
    exit() # 终止脚本

# 3. 查找并点击地址区域
print("正在查找地址区域 (stock-address)...")
# 直接定位 class 为 'stock-address' 的整个区域
stock_address_area = driver.ele('css:.stock-address', timeout=10) 

if stock_address_area:
    print("已找到地址区域，准备点击...")
    stock_address_area.click()
    print("已成功点击地址区域。")
else:
    print("错误：在页面上未找到地址区域 (stock-address)！")
    driver.quit()
    exit()

# # 3. 开始模拟点击操作
# # .ele() 方法用于定位页面上的元素
# # 'css:.activity-banner' 是一个CSS选择器，意思是“找到带有 activity-banner 这个class的元素”
# # .click() 方法就是模拟鼠标点击这个元素
# driver.ele('css:.activity-banner').click()

# # 等待2秒钟，让页面有时间响应上一次点击（比如弹窗出现或页面刷新）
# time.sleep(2)

# # 再次定位并点击一个元素
# # 这里的CSS选择器更复杂，'.get-module-normal-content-btn.get-module-btn'
# # 意思是“找到一个同时拥有 get-module-normal-content-btn 和 get-module-btn 这两个class的元素”
# # 这很可能是一个“领取优惠”或“立即参与”之类的按钮
# driver.ele('css:.get-module-normal-content-btn.get-module-btn').click()

# # 等待1秒钟
# time.sleep(1)

# # 进行第三次点击
# # 定位一个同时拥有 b1 和 bk 这两个class的元素并点击
# # 这种简短的class名通常是经过压缩的，可能是最终的“确认”或“抢购”按钮
# driver.ele('css:.b1.bk').click()

# 4. 在弹出的地址选择器中选择省份 (最终修正版)
print("等待地址选择列表出现...")

# -------------------【这里是关键】-------------------
# 我们等待 id为'area-2024'的元素 获得 'ui-area-hover' 这个class
# 这标志着地址选择列表已激活并可见
address_list_active = driver.wait.ele_displayed('css:#area-2024.ui-area-hover', timeout=10)

if address_list_active:
    print(f"地址选择弹窗已出现，正在直接查找 '{TARGET_PROVINCE}' 链接...")
    try:
        # 使用 f-string 将变量嵌入到 XPath 语句中
        province_link = driver.ele(f"xpath://a[contains(., '{TARGET_PROVINCE}')]")
        
        if province_link:
            print(f"已找到 '{TARGET_PROVINCE}' 链接，准备点击...")
            province_link.click()
            print(f"已成功选择 '{TARGET_PROVINCE}'。")
        else:
            print(f"错误：在地址列表里没有找到包含 '{TARGET_PROVINCE}' 的链接。")
            driver.quit()
            exit()
            
    except Exception as e:
        print(f"选择 '{TARGET_PROVINCE}' 时发生意外错误: {e}")
        driver.quit()
        exit()
else:
    print("错误：点击地址区域后，地址选择列表没有按预期出现！")
    driver.quit()
    exit()

# 5. 点击【立即领取】按钮 (最终健壮版)
print("地址选择完成，现在查找【立即领取】按钮...")
# 使用 eles 获取所有 class 为 'pay-right-text' 的元素
claim_buttons = driver.eles('css:.pay-right-text', timeout=10)

if claim_buttons:
    clicked = False
    print(f"找到了 {len(claim_buttons)} 个【立即领取】按钮，正在筛选可见的那个...")
    
    # 遍历所有找到的按钮
    for button in claim_buttons:
        # 判断按钮是否真实可见
        if button.states.is_displayed:
            print("已找到可见的【立即领取】按钮，准备点击...")
            try:
                button.click()
                print("已点击【立即领取】。")
                clicked = True
                break  # 点击成功后就跳出循环
            except Exception as e:
                # 即使可见，也可能因为其他原因点击失败，打印错误后继续尝试下一个
                print(f"尝试点击一个可见按钮失败: {e}")
                continue
    
    if not clicked:
        print("错误：找到了【立即领取】按钮，但它们都不可见或无法点击！")
        driver.quit()
        exit()
else:
    print("未找到【立即领取】按钮，可能该地址无货或无优惠券。")
    driver.quit()
    exit()

# 6. 在弹出的优惠券窗口中，高频点击最终确认按钮
print("等待优惠券弹窗出现...")

final_button = driver.wait.ele_displayed('#qualification_0', timeout=10)

if final_button:
    print("已找到最终确认按钮，进入最终等待阶段...")
    
    # --- 阶段二：攻击等待 ---
    # 等待直到最终点击时间
    now = datetime.now()
    sleep_duration_for_click = (final_click_start_time - now).total_seconds()
    if sleep_duration_for_click > 0:
        print(f"准备就绪，将休眠 {sleep_duration_for_click:.2f} 秒，直到攻击时间...")
        time.sleep(sleep_duration_for_click)
    
    # --- 阶段三：攻击 ---
    print(f"\n--- 攻击阶段开始，时间: {datetime.now().strftime('%H:%M:%S.%f')} ---")
    print(f"将持续点击直到 {final_click_end_time.strftime('%H:%M:%S')}")
    
    click_count = 0
    
    # 核心修改：循环条件变为当前时间小于结束时间
    while datetime.now() < final_click_end_time:
        try:
            final_button.click()
            click_count += 1
        except Exception:
            pass
            
    total_duration = (datetime.now() - final_click_start_time).total_seconds()
    print(f"攻击阶段结束。总时长: {total_duration:.2f} 秒，总共尝试点击 {click_count} 次。")

else:
    print("错误：点击'立即领取'后，最终确认按钮没有出现！")
    driver.quit()
    exit()

# ... 脚本的最后收尾工作 ...
print("所有指定操作已完成！")