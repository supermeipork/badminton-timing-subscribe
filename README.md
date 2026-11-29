# SZPU 羽毛球场馆自动化预约脚本

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Requests](https://img.shields.io/badge/Requests-HTTP%20Library-green.svg)
![Proxy](https://img.shields.io/badge/Proxy-Supported-orange.svg)
![License](https://img.shields.io/badge/License-MIT-purple.svg)

这是一个专为深圳职业技术大学（SZPU）羽毛球馆设计的自动化预约脚本。

该工具利用 Python 的 `requests` 库和多线程并发技术，在开放预约的精确毫秒级发送 POST 请求。它集成了自动 VPN 登录触发、动态日期计算，并支持通过本地代理绕过网络限制。

## 核心特性

- **毫秒级精确计时**：在倒计时最后 2 秒取消 `time.sleep()` 延迟，保持 CPU 活跃，确保在目标时间（例如 07:59:59.800）精准触发多线程请求。
- **自动预登录序列**：调用外部模块 (`auto_login_with_password`)，在抢场时间前 10 分钟自动建立 EasyConnect VPN 连接。
- **动态载荷构建**：自动计算明天的日期并填入 `day` 参数，动态构造请求所需的 JSON 数据体 (`fieldinfo`)。
- **多线程高频并发**：在触发瞬间启动多个并发线程（默认配置为 5 个），在服务器高并发压力下最大化抢场成功率。
- **本地代理支持**：支持将流量路由至本地代理端口（如 Clash 的 `127.0.0.1:7890`），保障网络请求的稳定与连通。

## 环境依赖

请确保你的系统已安装 Python，并安装以下依赖库：

```bash
pip install requests

注意：你需要将处理 Token 刷新和 VPN 登录的 auth_module.py 与 autoeasyconnectlogin.py 文件放置在与主脚本相同的目录下。

参数配置
在运行脚本前，请根据实际情况修改源码中的具体参数：

目标时间：脚本默认目标为明天的日期。请根据系统实际开放时间修改 TARGET_TIME 和 get_target_datetime() 函数。

场馆详情：修改 fieldinfo_data 字典以选择你的目标场地：

fieldinfo_data = [{
    "day": "",                      # 脚本将自动计算并填入
    "startTime": "14:00",           # 预约开始时间
    "endTime": "16:00",             # 预约结束时间
    "placeShortName": "lxdymq2",    # 场地编号代码
    "name": "留仙洞羽毛球2"         # 场地显示名称
}]
身份验证 Token：更新 PAYLOAD 字典中的 token 字段。确保 cardIndex 和 txUserIds（同行人 ID）与你的账户信息一致。

代理设置：如果不使用端口为 7890 的本地网络代理（如 Clash），请更新 PROXIES 字典，或直接删除代码中更新代理的部分。

系统将显示锁定的目标时间，在提前 10 分钟自动执行预登录，并在设定的毫秒级触发点瞬间发射多线程 POST 请求。

免责声明
本项目仅供计算机网络和自动化技术的学习与研究使用。请合理使用，并严格遵守学校的网络使用规范。因滥用此脚本导致的任何账号封禁或其他处罚，开发者概不负责。
