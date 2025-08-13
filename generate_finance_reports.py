import os
import requests

API_URL = "https://api.siliconflow.cn/v1/chat/completions"
API_KEY = "sk-hlkiicmbfuvuswbdhfaqxeptjmwfgugjmcguysbqbtpqhebv"
MODEL_NAME = "Qwen/Qwen3-8B"

INPUT_DIR = "aggregated_output"
OUTPUT_DIR = "analysis_results"

os.makedirs(OUTPUT_DIR, exist_ok=True)

PROMPT_TEMPLATE = """
你是一位资深财经分析师，请基于以下财经新闻生成一份专业、全面的财经研报。报告分五个部分：

1. 宏观经济形势概览  
请详细描述当前宏观经济环境，包括政策、市场、国际因素等，内容丰富，全面分析。

2. 重点行业动态分析  
请深入分析相关行业的最新动态、资金流向、市场表现及趋势，体现专业视角。

3. 金融市场表现与趋势预测  
详细讲述金融市场各板块表现、资金轮动和未来趋势预测，内容充分。

4. 投资策略建议  
基于前面分析，提出具体、可操作的投资策略和建议，覆盖配置与操作细节。

5. 风险提示  
全面列举当前市场和行业面临的主要风险，分析其影响并提出防范建议。

请注意：

- 不要输出“---”、“####”等符号  
- 不要出现“（200字）”等字数提示  
- 用专业财经术语，语言流畅，内容详尽，逻辑清晰  
- 保持报告结构完整，分段清晰  

以下是新闻摘要：  
{news_summary}
"""

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def generate_report(text):
    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": PROMPT_TEMPLATE.format(news_summary=text)}
        ],
        "temperature": 0.7,
        "max_tokens": 2000
    }
    response = requests.post(API_URL, json=data, headers=headers)
    response.raise_for_status()
    result = response.json()
    return result["choices"][0]["message"]["content"]

def run():
    print("📌 正在运行 generate_finance_reports.py ...")
    for filename in os.listdir(INPUT_DIR):
        if filename.endswith(".txt"):
            filepath = os.path.join(INPUT_DIR, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            print(f"📄 正在生成行业报告：{filename}")
            try:
                report = generate_report(content)
            except Exception as e:
                print(f"❌ 调用AI接口失败：{e}")
                continue

            report_filename = filename.replace("聚合摘要.txt", "研报.txt")
            report_path = os.path.join(OUTPUT_DIR, report_filename)

            with open(report_path, "w", encoding="utf-8") as f:
                f.write(report)

            print(f"✅ 已生成报告文件：{report_path}")

if __name__ == "__main__":
    run()
