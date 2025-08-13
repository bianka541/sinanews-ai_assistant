import os
import glob
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

# 获取最新文件
def get_latest_file(folder_path, extensions=["xlsx", "csv"]):
    files = []
    for ext in extensions:
        files.extend(glob.glob(os.path.join(folder_path, f"*.{ext}")))
    if not files:
        print("未找到符合条件的文件")
        return None
    latest_file = max(files, key=os.path.getmtime)
    return latest_file

# 读取标题和链接
def read_titles_and_links(file_path):
    try:
        if file_path.endswith(".xlsx"):
            df = pd.read_excel(file_path)
        elif file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            print("不支持的文件格式")
            return pd.DataFrame()
        if not {"标题", "链接"}.issubset(df.columns):
            print("文件中缺少‘标题’或‘链接’列")
            return pd.DataFrame()
        return df[["标题", "链接"]].dropna(subset=["链接"])
    except Exception as e:
        print(f"读取文件失败: {e}")
        return pd.DataFrame()

# 抓取正文
def fetch_article_content(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            print(f"请求失败 {url} 状态码: {resp.status_code}")
            return ""
        soup = BeautifulSoup(resp.content, "html.parser")

        # 尝试找到正文主要标签
        article = soup.find('div', class_='article') or soup.find('div', id='article') or soup.find('div', class_='main-content')
        if not article:
            # fallback: 所有 p 标签拼接
            ps = soup.find_all('p')
            return '\n'.join(p.get_text(strip=True) for p in ps if p.get_text(strip=True))

        # 去除广告等非正文元素
        for tag in article.find_all(['script', 'style', 'img', 'iframe', 'advertisement', 'div']):
            tag.decompose()

        return article.get_text(separator='\n', strip=True)
    except Exception as e:
        print(f"抓取正文异常 {url}: {e}")
        return ""

# 保存到 Excel
def save_news_content(df_news):
    folder = "news_content"
    os.makedirs(folder, exist_ok=True)
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(folder, f"news_content_{now}.xlsx")
    df_news.to_excel(output_path, index=False)
    print(f"已保存正文文件：{output_path}")

# 主功能封装
def run():
    print("📌 正在运行 fetch_and_save_news.py ...")
    output_folder = "output"
    latest_file = get_latest_file(output_folder)
    if not latest_file:
        return

    print("读取文件:", latest_file)
    df = read_titles_and_links(latest_file)
    if df.empty:
        print("没有有效数据")
        return

    titles, contents = [], []
    for idx, row in df.iterrows():
        title, link = row["标题"], row["链接"]
        print(f"\n📰 抓取：{title}\n🔗 链接：{link}")
        content = fetch_article_content(link) or "正文抓取失败或为空"
        titles.append(title)
        contents.append(content)
        time.sleep(1)

    df_news = pd.DataFrame({"标题": titles, "正文": contents})
    save_news_content(df_news)

# 如果直接运行该文件，则调用 run()
if __name__ == "__main__":
    run()
