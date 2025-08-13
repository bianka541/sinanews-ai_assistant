# main.py
import sina_news_spider
import fetch_and_save_news
import news_clean_and_classify
import group_by_industry
import generate_finance_reports
import txt_to_pdf_latest
import send_email

def main():
    print("📥 [1/7] 抓取新浪财经新闻...")
    sina_news_spider.run()

    print("📰 [2/7] 抓取每篇新闻内容并保存...")
    fetch_and_save_news.run()

    print("🧹 [3/7] 清洗内容并初步分类...")
    news_clean_and_classify.run()

    print("🏷️ [4/7] 按行业聚类/归类处理...")
    group_by_industry.run()

    print("📑 [5/7] 生成财经报告 TXT...")
    generate_finance_reports.run()

    print("📄 [6/7] 将报告转换为 PDF...")
    txt_to_pdf_latest.run()

    print("📧 [7/7] 发送邮件报告...")
    send_email.run()

    print("✅ 全流程执行完毕！")

if __name__ == "__main__":
    main()
