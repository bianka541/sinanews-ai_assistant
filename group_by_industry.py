import os
import pandas as pd
from datetime import datetime
import glob

INPUT_DIR = "classified_output"
OUTPUT_DIR = "aggregated_output"

MAX_TOTAL_LENGTH = 4000
MAX_PARAGRAPH_LENGTH = 200

def run():
    print("📌 正在运行 group_by_industry.py ...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 过滤掉临时文件~$开头
    excel_files = [f for f in glob.glob(os.path.join(INPUT_DIR, "*.xlsx")) if not os.path.basename(f).startswith("~$")]
    if not excel_files:
        raise FileNotFoundError(f"{INPUT_DIR} 文件夹下没有找到有效的 Excel 文件")

    latest_file = max(excel_files, key=os.path.getctime)
    print(f"📄 读取最新Excel文件：{latest_file}")

    df = pd.read_excel(latest_file)

    required_columns = {"标题", "正文", "全文", "行业分类"}
    if not required_columns.issubset(df.columns):
        raise ValueError(f"Excel中必须包含字段：{required_columns}")

    today = datetime.now().strftime("%Y%m%d")
    grouped = df.groupby("行业分类")

    for domain, group in grouped:
        paragraphs = []
        current_length = 0

        for _, row in group.iterrows():
            title = str(row["标题"]).strip()
            content = str(row["正文"]).strip().replace("\n", " ")
            short_paragraph = f"【{title}】\n{content[:MAX_PARAGRAPH_LENGTH]}..."

            if current_length + len(short_paragraph) > MAX_TOTAL_LENGTH:
                break

            paragraphs.append(short_paragraph)
            current_length += len(short_paragraph)

        summary_text = "\n\n".join(paragraphs)
        filename = f"{domain}_{today}_聚合摘要.txt"
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(summary_text)

        print(f"✅ 已生成行业分类聚合摘要文件：{filepath}")

if __name__ == "__main__":
    run()
