import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
import hashlib
import json

# 加载配置与代理
BASE_DIR = Path(__file__).resolve().parent.parent
env_path = BASE_DIR / "config" / ".env"
load_dotenv(env_path)

proxy = os.getenv("LOCAL_PROXY")
if proxy:
    os.environ["https_proxy"] = proxy
    os.environ["http_proxy"] = proxy

class GeminiClient:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("未找到 API Key")
        
        self.client = genai.Client(api_key=api_key)
        
        # === 智能策略链 ===
        # 程序会按顺序尝试这些模型
        # 逻辑：先试最强 -> 再试最新 -> 最后试最稳
        self.model_chain = [
            "gemini-2.5-pro",         # 旗舰：逻辑最强
            "gemini-2.0-flash",       # 次旗舰：速度与智能平衡
            "gemini-1.5-pro-latest",  # 上代旗舰：配额可能不同
            "gemini-flash-latest",    # 保底：通常免费配额最足
            "gemma-3-27b-it"          # 备胎：开源系列
        ]

    def get_response_with_fallback(self, prompt):
        """
        核心方法：自动尝试列表中的模型，直到成功或全部失败
        """
        last_error = None
        
        # 法律专家系统指令
        sys_instruct = (
            "你是一位精通中国法律的资深专家。请提供严谨、有逻辑的回答。"
            "分析框架：1.概念界定 2.构成要件 3.实务难点。"
        )

        print("\n" + "—"*10 + " 正在寻找可用通路 " + "—"*10)

        for model_name in self.model_chain:
            # 格式化模型名称
            full_model_name = model_name if model_name.startswith("models/") else f"models/{model_name}"
            
            try:
                print(f" -> 正在尝试连接: [{model_name}] ... ", end="")
                sys.stdout.flush() # 强制刷新缓冲区显示文字

                # 发起请求
                response = self.client.models.generate_content(
                    model=full_model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=sys_instruct,
                        temperature=0.3,
                    )
                )
                
                print("✅ 成功！")
                # 返回结果和当前成功的模型名
                return response.text, model_name

            except Exception as e:
                error_str = str(e)
                # 识别是否为“资源耗尽”或“模型未找到”
                if "429" in error_str or "404" in error_str or "quota" in error_str.lower():
                    print("❌ (配额不足或无权限)，切换下一个...")
                    last_error = error_str
                    continue # 继续循环下一个模型
                else:
                    # 如果是其他严重错误（如断网），直接抛出
                    print(f"\n❌ 网络/未知错误: {error_str}")
                    raise e
        
        # 如果循环结束还没成功
        return None, f"所有模型均尝试失败。最后一次错误: {last_error}"
    def get_cache_path(self, prompt):
        """将问题转化为 MD5 文件名"""
        # 确保 prompt 编码一致
        hash_object = hashlib.md5(prompt.encode('utf-8'))
        file_name = f"{hash_object.hexdigest()}.json"
        # 建议在项目根目录新建一个 cache 文件夹
        cache_dir = BASE_DIR / "cache"
        cache_dir.mkdir(exist_ok=True) # 文件夹不存在则创建
        return cache_dir / file_name

    def save_to_cache(self, prompt, response_text, model_name):
        """保存答案"""
        path = self.get_cache_path(prompt)
        data = {
            "prompt": prompt,
            "response_text": response_text,
            "model_name": model_name,
            "timestamp": time.time()
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_from_cache(self, prompt):
        """读取答案"""
        path = self.get_cache_path(prompt)
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None
