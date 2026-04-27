import os
import time

USERNAME = "250100172"  # 替换为你的真实账号
PASSWORD = "@Zmd070709"  # 替换为你的真实密码
URL = "vpn.szpu.edu.cn" 

def auto_login_with_password():
    print("开始登录流程...")
    
    os.system("adb shell monkey -p com.sangfor.vpn.client.phone -c android.intent.category.LAUNCHER 1")
    time.sleep(10) # 启动慢，多等两秒

    os.system("adb shell input tap 160 1655") 
    time.sleep(1)

    os.system("adb shell input tap 440 2000") 
    time.sleep(1)
    # 模拟同时按下 Ctrl 和 A
    os.system("adb shell input keycombination 113 29")
    time.sleep(1)
    for _ in range(15): os.system("adb shell input keyevent 67") # 退格清空
    os.system(f"adb shell input text '{URL}'")
    time.sleep(1)

    os.system("adb shell input keyevent 4")  # 发送安卓系统物理“返回”键
    time.sleep(1)  # 务必加 1 秒睡眠，等键盘完全降下去的动画走完

    os.system("adb shell input tap 510 2180") 
    time.sleep(5) # 点击连接后，等待较长时间让它连接上VPN
        
    # 1. 点击用户名框 (假设 Y坐标是 1400，请自行修改)
    os.system("adb shell input tap 450 1850") 
    time.sleep(1)
    os.system("adb shell input keycombination 113 29")
    time.sleep(1)
    for _ in range(15): os.system("adb shell input keyevent 67") # 退格清空
    os.system(f"adb shell input text '{USERNAME}'")
    time.sleep(1)

    os.system("adb shell input keyevent 4")  # 发送安卓系统物理“返回”键
    time.sleep(1)  # 务必加 1 秒睡眠，等键盘完全降下去的动画走完
    
    # 2. 点击密码框 (假设 Y坐标是 1650，请自行修改)
    os.system("adb shell input tap 450 2015") 
    time.sleep(1)
    os.system("adb shell input keycombination 113 29")
    time.sleep(1)
    for _ in range(15): os.system("adb shell input keyevent 67")
    # 🚨 极其重要：密码里的 @ 必须加反斜杠 \ 转义，否则会被系统吞掉！
    os.system(f"adb shell input text '{PASSWORD}'") 
    time.sleep(1)

    os.system("adb shell input keyevent 4")  # 发送安卓系统物理“返回”键
    time.sleep(1)  # 务必加 1 秒睡眠，等键盘完全降下去的动画走完

    os.system("adb shell input tap 540 2200") 
    time.sleep(5)
    print("已点击登录")

    os.system("adb shell monkey -p com.gorillasoftware.everyproxy -c android.intent.category.LAUNCHER 1")

if __name__ == "__main__":
    auto_login_with_password()
