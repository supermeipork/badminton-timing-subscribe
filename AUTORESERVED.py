import requests
import time
import json
from datetime import datetime
import concurrent.futures

from auth_module import get_fresh_token
from autoeasyconnectlogin import auto_login_with_password

# ================= 代理与基础配置 =================
TARGET_URL = "https://ydsz.szpu.edu.cn/easyserpClient/place/reservationPlace"

#  Clash 本地端口，将流量导向手机
PROXIES = {
    "http": "http://127.0.0.1:7890",
    "https": "http://127.0.0.1:7890"
}

# 精简后的 Headers，保留最核心的几个即可，避免引起防火墙警觉
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/x-www-form-urlencoded", # 必须是表单格式
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Origin": "https://ydsz.szpu.edu.cn",
    "Referer": "https://ydsz.szpu.edu.cn/easyserp/index.html"
}

# ================= 构造请求载荷 (Payload) =================
# 把场地信息写成字典，然后转成 JSON 字符串，requests 发送时会自动帮我们做 URL 编码

from datetime import timedelta # 确保顶部引入了 timedelta

# # 自动计算明天的日期
# tomorrow = datetime.now() + timedelta(days=1)
# # tomorrow = datetime.now() 
# target_date = tomorrow.strftime('%Y-%m-%d')

fieldinfo_data = [{
    "day": "",              # 使用动态计算的明天日期
    "startTime": "14:00",            # 开始时间
    "endTime": "16:00",              # 结束时间·
    "placeShortName": "lxdymq2",     # 留仙洞 6 号场
    "name": "留仙洞羽毛球2"            # 场地名称
}]

# fieldinfo_data = [{
#     "day": "2026-03-23",             # 日期
#     "startTime": "16:00",            # 开始时间
#     "endTime": "18:00",              # 结束时间
#     "placeShortName": "xlhymq12",    # 场地编号 (12号场)
#     "name": "西丽湖羽毛球12"         # 场地名称
# }]

PAYLOAD = {
    "token": "67A25260908BA6462FD0B31098A2F87F", # 【每日必改】你的登录验证 Token
    "shopNum": "1002",
    "fieldinfo": json.dumps(fieldinfo_data, ensure_ascii=False), # 将上面的字典转为 JSON 字符串
    "oldTotal": "30.0",
    "cardPayType": "0",
    "type": "留仙洞羽毛球",
    "offerId": "",
    "offerType": "",
    "total": "30.0",
    "premerother": "",
    "cardIndex": "1237208466", # 卡号/账户索引，通常不变
    "masterCardNum": "",
    "zengzhiMoney": "0",
    "txUserIds": "[25325]" # 同行人 ID 列表字符串
}

# ================= 参数设置 =================
TARGET_TIME = "07:59:59.800" # 早上 8 点场，提前 200 毫秒抢跑
THREAD_COUNT = 5             # 并发 5 个线程

# 建立持久化会话
session = requests.Session()
session.proxies.update(PROXIES)
session.headers.update(HEADERS)

def send_booking_request(thread_id):
    """发射子弹：单次发包"""
    try:
        # 这里必须用 data=PAYLOAD，绝对不能用 json=PAYLOAD
        # verify=False 对应 cURL 里的 --insecure，忽略证书错误加快速度
        response = session.post(TARGET_URL, data=PAYLOAD, timeout=15 , verify=False)
        current_time = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        
        print(f"[线程 {thread_id}] 时间: {current_time} | 状态码: {response.status_code} | 响应: {response.text}")
        
        # 判断成功的逻辑：返回的数据里如果包含订单号，或者明确有 "success":true 等字眼
        # if response.status_code == 200 and ("成功" in response.text or "true" in response.text):
        if response.status_code == 200 and ("成功" in response.text or "true" in response.text or "success" in response.text):
            return True
        return False
    
    except requests.exceptions.ConnectionError:
        print(f"[线程 {thread_id}] 目标服务器可能还没开机，或网络拒绝连接！")
        return False
    except requests.exceptions.Timeout:
        print(f"[线程 {thread_id}] 请求超时，深职院服务器卡死了！")
        return False
    except Exception as e:
        print(f"[线程 {thread_id}] 请求异常: {e}")
        return False

# ================= 4. 倒计时与主控逻辑 =================
def get_target_datetime():
    """计算下一次精确的开火时间对象"""
    now = datetime.now()
    # 设定目标时间为当天的 07:59:59.800
    target = now.replace(hour=10, minute=5, second=59, microsecond=800000)
    
    # 如果你运行脚本的时候，今天的 8 点已经过了（比如晚上运行），那就把目标定为明天早上 8 点
    # if now > target:
    #     from datetime import timedelta
    #     target += timedelta(days=1)
    return target

def main():
    print("==================================================")
    print(f"场馆自动化抢场系统启动")
    print(f"代理通道: {PROXIES['http']}")
    
    target_dt = get_target_datetime()
    print(f"锁定抢场时间: {target_dt.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}")
    print("==================================================")
    
    requests.packages.urllib3.disable_warnings()
    success_flag = False

    token_fetched = False

    vpn_triggered = False

    while True:
        now = datetime.now()
        # 计算当前时间距离开火时间，还剩多少秒
        time_left = (target_dt - now).total_seconds()

        # 在距离开抢还有 10 分钟（600秒）的时候，去登录easyconnect
        if time_left < 610 and not vpn_triggered:
            auto_login_with_password()
            vpn_triggered = True
            from datetime import timedelta
            actual_booking_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            fieldinfo_data[0]["day"] = actual_booking_date
            PAYLOAD["fieldinfo"] = json.dumps(fieldinfo_data, ensure_ascii=False)
            
            print(f"\n目标预约日期已锁定为: {actual_booking_date}")

        # 在距离开抢还有 3 分钟（180秒）的时候，去进货 Token
        # if 178 < time_left < 182 and not token_fetched:
        # if time_left < 182 and not token_fetched:

            
            # new_token = get_fresh_token() # 调用 auth_module 里的函数
            # if new_token:
            #     PAYLOAD["token"] = new_token # 把拿到的新鲜 Token 动态注入到 PAYLOAD 字典里
            #     token_fetched = True
            #     print("\n已最新 Token，准备就绪！")
            # else:
            #     print("\n警告：获取 Token 失败，请检查 auth_module 设置！")
            #     token_fetched = True # 标记已尝试，避免死循环请求报错

        if time_left > 2:
            # 距离开火还有 2 秒以上，每秒睡一次，给电脑省电
            time.sleep(1)
        elif time_left > 0:
            # 距离开火不足 2 秒，进入“战备状态”，取消睡眠，CPU狂转，保证毫秒级不掉链子
            pass
        else:
            # 倒计时归零，开火！
            now_str = now.strftime("%H:%M:%S.%f")[:-3]
            print(f"\n [开抢] 当前时间: {now_str}，多线程并发触发！")
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=THREAD_COUNT) as executor:
                futures = {executor.submit(send_booking_request, i): i for i in range(THREAD_COUNT)}
                for future in concurrent.futures.as_completed(futures):
                    if future.result():
                        success_flag = True
                        print("\n 抢场成功！请立刻前往网页或微信小程序确认订单状态！")
                        break
            
            if not success_flag:
                print("\n 抢场失败。响应信息已打印，请排查报错原因。")
            break

if __name__ == "__main__":
    main()