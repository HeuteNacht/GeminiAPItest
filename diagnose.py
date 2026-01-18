import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# 1. 加载配置
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / "config" / ".env")

# 2. 设置代理
proxy = os.getenv("LOCAL_PROXY")
if proxy:
    os.environ["https_proxy"] = proxy
    os.environ["http_proxy"] = proxy
    print(f"[调试] 代理已加载: {proxy}")

def check_models():
    print("正在连接 Google 服务器...")
    api_key = os.getenv("GEMINI_API_KEY")
    
    try:
        client = genai.Client(api_key=api_key)
        # 获取模型列表
        pager = client.models.list()
        
        print("\n=== 你的 API Key 可用模型清单 ===")
        count = 0
        for model in pager:
            # 直接打印 name 属性，不做任何过滤
            # 通常格式为: models/gemini-1.5-flash
            if hasattr(model, 'name'):
                print(f"✅ {model.name}")
                count += 1
            else:
                print(f"✅ [未知结构] {model}")

        if count == 0:
            print("❌ 列表为空。连接成功，但账号下没有可见模型。")
            
    except Exception as e:
        print(f"\n❌ 查询失败: {e}")

if __name__ == "__main__":
    check_models()
