# main.py
import os
import time
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


def create_driver():
    """创建 Selenium ChromeDriver"""
    options = Options()
    options.add_argument("--disable-gpu")
    # options.add_argument("--headless")  # 如果不想打开浏览器界面可启用
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver


def scrape_news(section_name, section_url):
    """爬取单个板块的新闻标题和链接"""
    print(f"\n🚀 开始爬取【{section_name}】板块...")
    driver = create_driver()
    driver.get(section_url)
    time.sleep(2)  # 等待网页加载

    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')

    # 注意：这里的选择器可能需要根据实际网页结构调整
    articles = soup.select('div.news-item a')

    data = []
    for article in articles:
        title = article.get_text(strip=True)
        href = article.get('href')
        if title and href and href.startswith("http"):
            data.append({"栏目": section_name, "标题": title, "链接": href})

    driver.quit()
    print(f"✅ {section_name} 板块共采集到 {len(data)} 篇新闻")
    return data


def run():
    """主运行逻辑"""
    SECTIONS = {
        "股票": "https://finance.sina.com.cn/stock/",
        "基金": "https://finance.sina.com.cn/fund/",
        "理财": "https://finance.sina.com.cn/money/"
    }

    all_data = []
    for section, url in SECTIONS.items():
        news_data = scrape_news(section, url)
        all_data.extend(news_data)

    if not all_data:
        print("❌ 没有采集到任何新闻，程序结束。")
        return

    # 创建 output 文件夹
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    # 保存到 Excel
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_path = os.path.join(output_dir, f"sina_finance_news_{timestamp}.xlsx")
    df = pd.DataFrame(all_data)
    df.to_excel(output_path, index=False)

    print(f"🎉 数据已保存到文件：{output_path}")


if __name__ == "__main__":
    run()
