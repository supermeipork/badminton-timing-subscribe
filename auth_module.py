# auth_module.py
import requests

def get_fresh_token():
    """
    独立模块：负责向深职院服务器申请最新的 Token
    返回: 成功返回 token 字符串，失败返回 None
    """
    print(" [鉴权模块] 正在向服务器申请今天的新鲜 Token...")
    
    # 【更新】根据抓包修正的精确登录 URL
    LOGIN_URL = "https://ydsz.szpu.edu.cn/easyserpClient/memberLogin/logined3"
    
    # 【更新】根据抓包填入的全部 5 个精确参数
    login_params = {
        "mobile": "9027A88B4A1B4908FED5453D03C04415",
        "account": "67A25260908BA6462FD0B31098A2F87F",
        "role": "A3D26241415B32E2BA15E603FCCC2B39",
        "name": "1B130C3A67B4825F614902C82A56B0547159D96AE5BA7E97ECA57451503366B1",
        "clubMemberCode": "szzyjsxy0"
    }
    
    # 【优化】还原完整的 Headers，深度伪装成真实浏览器，避免被拦截
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
        "Referer": "https://ydsz.szpu.edu.cn/easyserp/index.html",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "sec-ch-ua": '"Chromium";v="146", "Not-A.Brand";v="24", "Google Chrome";v="146"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"'
    }

    try:
        # GET 请求，自动将 params 拼接到 URL 后面
        response = requests.get(LOGIN_URL, params=login_params, headers=headers, timeout=5, verify=False)
        
        if response.status_code == 200:
            # 【优化】防止服务器返回一段 HTML 报错页面而不是 JSON，导致代码崩溃
            try:
                res_json = response.json()
            except ValueError:
                print(f" 返回的不是有效的 JSON 格式，可能是服务器在维护。响应内容: {response.text}")
                return None
            
            # 【优化】智能提取 Token，兼容不同的 JSON 嵌套结构
            token = None
            # if "data" in res_json and isinstance(res_json["data"], dict) and "token" in res_json["data"]:
            if "data" in res_json and "infa" in res_json["data"]:
                token = res_json["data"]["infa"].get("openid")

            if not token and "token" in res_json:
                     token = res_json["token"]
            
            if token:
                # 打印首尾，隐藏中间部分，保持控制台整洁
                print(f"成功获取新鲜 Token(openid):{token}")
                return token
            else:
                print(f" 登录请求成功，但在返回结构中未找到 Token字段。服务器返回体: {res_json}")
                return None
        else:
            print(f" 登录接口拒绝访问，HTTP状态码: {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f" 网络连接异常 (服务器可能未开机或网络断开): {e}")
        return None
    except Exception as e:
        print(f"发生未知异常: {e}")
        return None

# 单独测试该文件时的入口
if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings() # 屏蔽 https 警告
    test_token = get_fresh_token()
    if test_token:
        print(f"\n 测试通过！抓取到的真实 Token 值为: {test_token}")
        print("现在该模块已经完美就绪，主程序可以直接调用它了！")