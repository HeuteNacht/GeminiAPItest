import sys
import time
import hashlib
import json
from pathlib import Path

# 确保能找到 src 模块
sys.path.append(".") 
from src.chat_logic import GeminiClient

def get_cache_manager(client):
    """
    为客户端动态添加缓存管理功能
    """
    # 定义缓存目录（项目根目录下的 cache 文件夹）
    CACHE_DIR = Path(__file__).resolve().parent / "cache"
    CACHE_DIR.mkdir(exist_ok=True)

    def get_prompt_hash(prompt):
        # 归一化处理：去除首尾空格并转为小写，确保 MD5 稳定性
        clean_prompt = prompt.strip().lower()
        return hashlib.md5(clean_prompt.encode('utf-8')).hexdigest()

    def load_cache(prompt):
        cache_file = CACHE_DIR / f"{get_prompt_hash(prompt)}.json"
        if cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return None
        return None

    def save_cache(prompt, response_text, model_name):
        # 严格校验：只有长度超过 10 且不含常见错误关键词的内容才允许缓存
        error_keywords = ["error", "quota", "unavailable", "未找到", "失败"]
        if response_text and len(response_text) > 10:
            if not any(kw in response_text.lower() for kw in error_keywords):
                cache_file = CACHE_DIR / f"{get_prompt_hash(prompt)}.json"
                data = {
                    "prompt": prompt,
                    "response_text": response_text,
                    "model_name": model_name,
                    "timestamp": time.time(),
                    "date": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                with open(cache_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)
                return True
        return False

    return load_cache, save_cache

def main():
    print("\n" + "="*60)
    print("      Gemini 法律研究助手 (本地缓存增强版 v5.1)")
    print("      策略: 优先读取 MD5 缓存 -> 智能切换 API 线路")
    print("="*60)

    try:
        client = GeminiClient()
        load_cache, save_cache = get_cache_manager(client)
        print("✅ 系统初始化完成 | 缓存引擎已就绪")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return

    print("\n[提示] 输入 'exit' 退出。相同问题第二次询问将秒回。")
    
    while True:
        try:
            user_input = input("\n⚖️  法律咨询 > ").strip()
            
            if not user_input:
                continue
            if user_input.lower() in ['exit', 'quit', '退出']:
                break
            
            start_time = time.time()
            
            # --- 1. 尝试从缓存读取 ---
            cached_result = load_cache(user_input)
            
            if cached_result:
                response_text = cached_result["response_text"]
                successful_model = f"{cached_result['model_name']} (Cached)"
                is_from_cache = True
            else:
                # --- 2. 缓存失效，请求 API ---
                response_text, successful_model = client.get_response_with_fallback(user_input)
                is_from_cache = False
            
            end_time = time.time()
            duration = end_time - start_time
            
            # --- 3. 结果处理与展示 ---
            if response_text:
                # 只有从 API 获取的成功结果才存入缓存
                if not is_from_cache:
                    save_cache(user_input, response_text, successful_model)

                print("\n" + "—"*20 + f" 分析报告 ({duration:.2f}s | {successful_model}) " + "—"*20)
                print(response_text)
                print("—"*70)
            else:
                print("\n❌ 无法获取有效回答。")
                print(f"调试信息: {successful_model}")
            
        except KeyboardInterrupt:
            print("\n退出中...")
            break
        except Exception as e:
            print(f"\n程序异常: {e}")

if __name__ == "__main__":
    main()
