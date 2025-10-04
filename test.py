# 导入 time 模块，用于添加延时
import time

# 从一个名为 DrissionPage 的库中导入 ChromiumPage 类
# DrissionPage 是一个新兴的、强大的Python浏览器自动化工具，可以看作是Selenium的升级版
from DrissionPage import ChromiumPage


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

# 4. 在弹出的地址选择器中选择 "福建" (最终 XPath 版)
print("等待地址选择弹窗出现...")

# 我们仍然需要等待弹窗里的某个元素出现，来确认弹窗已加载
# class="cur" 的 <li> 元素是一个很好的标志
address_popup_list_item = driver.wait.ele_displayed('css:li.cur', timeout=10)

if address_popup_list_item:
    print("地址选择弹窗已出现，正在直接查找 '福建' 链接...")
    try:
        # -------------------【这里是关键】-------------------
        # 使用 XPath 直接定位那个包含了“福建”文本的 <a> 链接
        # XPath 语法解释: //a[contains(., '福建')]
        # //a                  -> 在整个页面中查找 <a> 标签
        # [contains(., '福建')] -> 条件是：这个 <a> 标签的任意子孙节点中，包含“福建”这两个字
        fujian_link = driver.ele("xpath://a[contains(., '福建')]")
        
        if fujian_link:
            print("已找到 '福建' 链接，准备点击...")
            fujian_link.click()
            print("已成功选择 '福建'。")
        else:
            print("错误：在地址列表里没有找到包含 '福建' 的链接。")
            driver.quit()
            exit()
            
    except Exception as e:
        print(f"选择 '福建' 时发生意外错误: {e}")
        driver.quit()
        exit()
else:
    print("错误：点击地址区域后，地址选择弹窗没有出现！")
    driver.quit()
    exit()

# 5. 点击【立即领取】按钮
print("地址选择完成，现在查找【立即领取】按钮...")
# 使用 class 'pay-right-text' 来定位按钮，最长等待10秒
claim_button = driver.ele('css:.pay-right-text', timeout=10) 

# 判断是否成功找到按钮
if claim_button:
    print("已找到【立即领取】按钮，准备点击...")
    try:
        claim_button.click()
        print("已点击【立即领取】。")
    except Exception as e:
        # 增加一个try...except以防万一又遇到点击错误
        print(f"点击【立即领取】按钮时发生错误: {e}")
        driver.quit()
        exit()
else:
    # 如果10秒后仍然没找到
    print("未找到【立即领取】按钮，可能优惠券已领或页面结构已改变。")
    driver.quit()
    exit()

# 6. 在弹出的优惠券窗口中，点击最终确认按钮
print("等待优惠券弹窗出现...")

# 我们需要先等待这个按钮出现，以此确认弹窗已加载
# 使用 id 选择器 '#qualification_0' 来定位
final_button = driver.wait.ele_displayed('#qualification_0', timeout=10)

if final_button:
    print("已找到最终确认按钮，准备点击...")
    try:
        final_button.click()
        print("已点击最终确认按钮。")
    except Exception as e:
        print(f"点击最终确认按钮时发生错误: {e}")
        driver.quit()
        exit()
else:
    print("错误：点击'立即领取'后，最终确认按钮没有出现！")
    driver.quit()
    exit()

# ... 脚本的最后收尾工作 ...
print("所有指定操作已完成！")