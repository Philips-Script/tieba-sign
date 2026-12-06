import os
import requests
import sys

# 从 GitHub Secrets 环境变量中获取 BDUSS
BDUSS = os.environ.get("BDUSS")
if not BDUSS:
    print("❌ 错误：未找到 BDUSS 环境变量，请检查 Secrets 配置！")
    sys.exit(1)

# 构造纯净的 Cookie 请求头
headers = {
    "Cookie": f"BDUSS={BDUSS}",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_tbs():
    """获取贴吧防重放令牌 tbs"""
    url = "http://tieba.baidu.com/dc/common/tbs"
    try:
        res = requests.get(url, headers=headers).json()
        return res.get("tbs", "")
    except Exception as e:
        print(f"❌ 获取 tbs 失败: {e}")
        return ""

def get_followed_forums():
    """获取关注的贴吧列表"""
    url = "http://c.tieba.baidu.com/i/i/forum"
    try:
        res = requests.get(url, headers=headers).json()
        forums = res.get("like_forum", [])
        return [forum["forum_name"] for forum in forums]
    except Exception as e:
        print(f"❌ 获取贴吧列表失败: {e}")
        return []

def sign_in(forum_name, tbs):
    """执行签到"""
    url = "http://tieba.baidu.com/sign/add"
    data = {
        "ie": "utf-8",
        "kw": forum_name,
        "tbs": tbs
    }
    try:
        res = requests.post(url, headers=headers, data=data).json()
        if res.get("no") == 0:
            print(f"✅ 【{forum_name}】签到成功！")
        elif "已经签过" in res.get("error", ""):
            print(f"⚠️ 【{forum_name}】今日已签到。")
        else:
            print(f"❌ 【{forum_name}】签到失败: {res.get('error')}")
    except Exception as e:
        print(f"❌ 【{forum_name}】请求异常: {e}")

def main():
    print("🚀 开始执行贴吧自动签到...")
    tbs = get_tbs()
    if not tbs:
        print("❌ 无法获取 tbs，可能是 BDUSS 已失效，请重新获取！")
        return
        
    forums = get_followed_forums()
    if not forums:
        print("❌ 未获取到关注的贴吧，请检查账号状态。")
        return
        
    print(f"📋 共获取到 {len(forums)} 个关注的贴吧，准备签到...")
    for forum in forums:
        sign_in(forum, tbs)
        
    print("🎉 全部签到流程执行完毕！")

if __name__ == "__main__":
    main()
