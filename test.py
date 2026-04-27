def pre_heat_heartbeat(session):
    """【关键】在开抢前持续发送心跳，占领带宽隧道"""
    target = "https://ydsz.szpu.edu.cn/easyserp/index.html"
    try:
        # verify=False 提速，timeout=2 快速失败
        session.get(target, timeout=2, verify=False)
        return True
    except:
        return False
    
# 3. 【新增】提前 15 秒开始预热心跳（每秒一次）
# if 0.5 < time_left < 15:
if int(now.microsecond / 100000) == 0: # 每一秒的开头触发一次
    pre_heat_heartbeat(session)
    print(".", end="", flush=True) # 打印小点表示心跳正常

if time_left <= 0:
            print(f"\n[开抢] {now.strftime('%H:%M:%S.%f')}")
            
            # 使用阶梯发包，不要猛冲
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                # 线程 0：59.800 (抢跑)
                # 线程 1：59.850
                # 线程 2：59.900
                for i in range(3):
                    executor.submit(send_booking_request, i)
                    time.sleep(0.05) # 极短的间隔，保护 VPN 隧道