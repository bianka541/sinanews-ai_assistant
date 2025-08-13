import os
import pandas as pd
from datetime import datetime

# ===== 行业关键词字典 =====
INDUSTRY_KEYWORDS = {
    '科技': ['芯片', 'AI', '人工智能', '大模型', '半导体', '算法', '算力', '云计算', '智能手机'],
    '新能源': ['光伏', '锂电池', '储能', '风电', '新能源汽车', '钠电池', '充电桩'],
    '金融': ['银行', '证券', '基金', '券商', '利率', '美联储', '股市', '汇率', '贷款'],
    '房地产': ['楼市', '房地产', '房价', '土地拍卖', '住房贷款', '销售面积', '买房', '租赁'],
    '宏观经济': ['GDP', '通胀', '消费', '出口', '财政政策', '经济复苏', '失业率', '投资', '经济数据'],
}

# ===== 分类函数 =====
def classify_industry(text, keyword_dict=INDUSTRY_KEYWORDS):
    for industry, keywords in keyword_dict.items():
        if any(kw in text for kw in keywords):
            return industry
    return '其他'

# ===== 获取最新文件路径 =====
def get_latest_file(folder):
    files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.xlsx')]
    if not files:
        print("❌ 没有找到Excel文件，请先把数据放入 news_content 文件夹中")
        return None
    latest_file = max(files, key=os.path.getctime)
    return latest_file

# ===== 主运行函数 =====
def run(input_folder="news_content", output_folder="classified_output"):
    print("📌 正在运行 news_clean_and_classify.py ...")

    latest_file = get_latest_file(input_folder)
    if not latest_file:
        return

    print(f"✅ 读取最新文件：{latest_file}")

    try:
        df = pd.read_excel(latest_file)
    except Exception as e:
        print(f"❌ 读取Excel失败: {e}")
        return

    if not {'标题', '正文'}.issubset(df.columns):
        print("❌ Excel 中必须包含 '标题' 和 '正文' 两列")
        return

    # 去除含“评论”的标题
    df = df[~df['标题'].astype(str).str.contains('评论')].copy()

    df['全文'] = df['标题'].astype(str) + df['正文'].astype(str)
    df['行业分类'] = df['全文'].apply(classify_industry)

    os.makedirs(output_folder, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d_%H%M")
    output_path = os.path.join(output_folder, f"classified_news_{date_str}.xlsx")

    try:
        df.to_excel(output_path, index=False)
    except Exception as e:
        print(f"❌ 保存文件失败: {e}")
        return

    print(f"✅ 分类完成，已保存到：{output_path}")
    return output_path

if __name__ == "__main__":
    run()
