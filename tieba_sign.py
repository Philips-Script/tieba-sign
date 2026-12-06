import os
import sys
import requests
import re
import json

# 1. 从 GitHub Secrets 获取 BDUSS (请确保您在仓库设置里配置了 BDUSS)
BDUSS = os.environ.get("BDUSS")

if not BDUSS:
    print("❌ 致命错误: 未检测到 BDUSS 环境变量，请检查 GitHub Secrets 配置！")
    sys.exit(1)

# 2. 构造纯净的请求头 (强制使用 HTTPS 和 现代浏览器 UA)
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Cookie": f"BDUSS={BDUSS}",
    "Referer": "https://tieba.baidu.com/",
    "Origin": "https://tieba.baidu.com"
}

def get_tbs():
    """获取签到必需的 tbs 防重放令牌"""
    url = "https://tieba.baidu.com/dc/common/tbs"
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("is_login") == 1:
            return data.get("tbs")
        else:
            print("❌ 致命错误: Cookie 已失效，百度返回未登录状态！")
            sys.exit(1)
    except Exception as e:
        print(f"❌ 致命错误: 获取 tbs 失败 -> {e}")
        sys.exit(1)

def get_forums():
    """获取关注的贴吧列表 (使用官方 Web JSON 接口)"""
    url = "https://tieba.baidu.com/mo/q/newmoindex"
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        # 官方接口返回的数据结构在 data['like_forum'] 里
        forums_data = data.get("data", {}).get("like_forum", [])
        
        # 过滤出未签到的贴吧 (is_sign == 0)
        unsigned_forums = [f["forum_name"] for f in forums_data if f.get("is_sign") == 0]
        return unsigned_forums
    except Exception as e:
        print(f"❌ 致命错误: 获取贴吧列表失败 -> {e}")
        sys.exit(1)

def sign_in(tbs, forum_name):
    """执行单个贴吧签到"""
    url = "https://tieba.baidu.com/sign/add"
    data = {"ie": "utf-8", "kw": forum_name, "tbs": tbs}
    try:
        resp = requests.post(url, headers=headers, data=data, timeout=10)
        resp.raise_for_status()
        result = resp.json()
        
        if result.get("no") == 0:
            print(f"✅ [{forum_name}] 签到成功！")
        elif "已经签过" in result.get("error", ""):
            print(f"⚠️ [{forum_name}] 今日已签到。")
        else:
            print(f"❌ [{forum_name}] 签到失败: {result.get('error', '未知错误')}")
    except Exception as e:
        print(f"❌ [{forum_name}] 签到异常: {e}")

if __name__ == "__main__":
    print("🚀 开始执行贴吧自动签到...\n")
    
    # 获取令牌
    tbs_token = get_tbs()
    
    # 获取未签到列表
    forums = get_forums()
    
    if not forums:
        print("ℹ️ 没有需要签到的贴吧（可能已全部签到）。")
        sys.exit(0)
        
    print(f"📦 共获取到 {len(forums)} 个待签到的贴吧，开始执行...\n")
    
    # 循环签到
    for forum in forums:
        sign_in(tbs_token, forum)
        
    print("\n🎉 签到任务全部执行完毕！")
