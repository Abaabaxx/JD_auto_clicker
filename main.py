# 导入我们自己写的 test 模块里的 run_task 函数
from test import run_task
# 同样需要 multiprocessing 模块来管理进程
import multiprocessing
from datetime import datetime, timedelta # Add missing imports that are used in the main block implicitly
import time # Add missing imports

if __name__ == "__main__":
    # --- 总任务配置区 ---
    # 在这里添加或修改您想抢的所有任务
    tasks = [
        {
            'url': 'https://item.jd.com/100193804435.html',
            'province': '山东',
            'time': {
                'hour': 23, 'minute': 2,
                'warmup_minutes': 2,
                'click_start_seconds': 20,
                'click_until_minutes_after': 3
            }
        },
        {
            'url': 'https://item.jd.com/100193804435.html',
            'province': '福建',
            'time': {
                'hour': 23, 'minute': 2,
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
        # 注意：这里的 target 变成了我们从 test 模块导入的 run_task
        p = multiprocessing.Process(target=run_task, args=(task_config,))
        processes.append(p)
        p.start()

        # --- 这里是关键 ---
        # 每启动一个进程后，都暂停一小段时间
        # 给予每个浏览器实例充足的时间进行独立的初始化，避免资源冲突
        print(f"进程 for [任务: {task_config['province']}] 已启动，等待 3 秒后启动下一个...")
        time.sleep(3)

    for p in processes:
        p.join()

    print("所有任务已执行完毕。")
