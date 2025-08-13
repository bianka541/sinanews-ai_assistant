import os
import glob
import pandas as pd
import requests
import datetime
import time

# ✅ 替换为你的硅基流动 API Key
API_KEY = "sk-hlkiicmbfuvuswbdhfaqxeptjmwfgugjmcguysbqbtpqhebv"  # ←←← 替换成你的 Key
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen3-8B"  # ✅ 免费模型

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

# ✅ 查找 news_content 文件夹下最新的 Excel 文件
def find_latest_excel(folder):
    print(f"📁 正在扫描文件夹：{folder}")
    files = glob.glob(os.path.join(folder, "*.xlsx"))
    files = [f for f in files if not os.path.basename(f).startswith("~$")]
    if not files:
        print("⚠️ 未找到任何 Excel 文件")
        return None
    latest_file = max(files, key=os.path.getmtime)
    print(f"📄 找到最新文件：{latest_file}")
    return latest_file

# ✅ 调用硅基流动 AI 接口分析一篇新闻
def call_ai_analysis(title, content):
    prompt = (
        f"你是一名资深财经分析师，请阅读以下新闻，并回答：\n\n"
        f"标题：{title}\n"
        f"正文：{content}\n\n"
        f"请输出以下内容：\n"
        f"1. 所属行业或领域（如AI、房地产、金融科技）\n"
        f"2. 关键词（3~5个）\n"
        f"3. 新闻对金融市场可能造成的影响（简要描述）\n"
        f"4. 与其他行业/热点/新闻的关联（如适用）\n\n"
        f"请结构清晰简洁地输出分析结果。"
    )

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    try:
        response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except requests.exceptions.Timeout:
        return "分析失败：请求超时"
    except Exception as e:
        return f"分析失败：{str(e)}"

# ✅ 批量处理新闻并保存结果
def analyze_all_news(input_file, output_file):
    try:
        df = pd.read_excel(input_file)
    except Exception as e:
        print(f"❌ 无法读取 Excel 文件: {e}")
        return

    results = []

    print(f"\n📊 开始分析，共 {len(df)} 条新闻...\n")
    for idx, row in df.iterrows():
        title = str(row.get("标题", "")).strip()
        content = str(row.get("正文", "")).strip()

        if not title or not content:
            print(f"⚠️ 第 {idx + 1} 条新闻内容为空，跳过")
            continue

        print(f"🔍 分析第 {idx + 1} 条新闻：《{title[:25]}...》")
        analysis = call_ai_analysis(title, content)

        results.append({
            "标题": title,
            "正文": content,
            "AI分析结果": analysis
        })

        time.sleep(1.5)  # 防止触发频率限制

    result_df = pd.DataFrame(results)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    result_df.to_excel(output_file, index=False)
    print(f"\n✅ 所有新闻分析完成，结果已保存到：{output_file}")

# ✅ 主函数入口
if __name__ == "__main__":
    input_folder = "news_content"
    output_folder = "analysis_results"

    latest_file = find_latest_excel(input_folder)
    if not latest_file:
        print("❌ 没有找到新闻文件，请确认 news_content 文件夹下存在有效的 .xlsx 文件")
        exit()

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(output_folder, f"analysis_{timestamp}.xlsx")

    analyze_all_news(latest_file, output_path)
