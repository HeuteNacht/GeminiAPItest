import sys
import time
# 确保能找到 src 模块
sys.path.append(".") 
from src.chat_logic import GeminiClient

def main():
    print("\n" + "="*60)
    print("      Gemini 法律研究助手 (自动巡航版 v5.0)")
    print("      策略: 自动检测 API 权限，智能切换模型")
    print("="*60)

    try:
        client = GeminiClient()
        print("✅ 代理已加载 | 客户端初始化完成")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return

    print("\n[系统就绪] 请直接输入法律问题 (输入 'exit' 退出)")
    
    while True:
        try:
            user_input = input("\n⚖️  法律咨询 > ").strip()
            
            if not user_input:
                continue
            if user_input.lower() in ['exit', 'quit', '退出']:
                break
            
            start_time = time.time()
            
            # === 调用智能回退方法 ===
            response_text, successful_model = client.get_response_with_fallback(user_input)
            
            end_time = time.time()
            duration = end_time - start_time
            
            if response_text and successful_model in client.model_chain:
                print("\n" + "—"*20 + f" 分析报告 ({duration:.1f}s | By {successful_model}) " + "—"*20)
                print(response_text)
                print("—"*70)
            else:
                print("\n❌ 请求失败，所有线路拥堵。")
                print(f"调试信息: {successful_model}") # 这里的 successful_model 实际上是错误信息
            
        except KeyboardInterrupt:
            print("\n退出中...")
            break
        except Exception as e:
            print(f"\n程序异常: {e}")

if __name__ == "__main__":
    main()
