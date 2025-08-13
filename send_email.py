import os
import smtplib
from email.message import EmailMessage
from datetime import datetime

# ====== 配置区域 ======
EMAIL_ADDRESS = "3685710119@qq.com"
EMAIL_PASSWORD = "sobbreeseadlchji"  # 建议重新生成
RECIPIENTS = ["candybianka2@gmail.com", "b@example.com"]  # 多个收件人
PDF_FOLDER = "pdf_reports"  # PDF 文件根目录


def run():
    today_str = datetime.now().strftime("%Y%m%d")  # 20250809 这种格式

    # 查找包含今天日期的 PDF 文件
    pdf_files = []
    for root, _, files in os.walk(PDF_FOLDER):
        for file_name in files:
            if file_name.endswith(".pdf") and today_str in file_name:
                pdf_files.append(os.path.join(root, file_name))

    if not pdf_files:
        print(f"❌ 没有找到包含今天日期({today_str})的 PDF 文件。")
        return

    # 循环发送给每个收件人
    for recipient in RECIPIENTS:
        msg = EmailMessage()
        msg["Subject"] = f"{today_str} 财经分析报告"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = recipient
        msg.set_content(
            "各位好，附件是今天自动生成的财经分析报告，请查收。\n"
            "本报告由AI生成，不构成投资建议，仅供参考。"
        )

        # 添加附件
        for file_path in pdf_files:
            try:
                with open(file_path, "rb") as f:
                    file_data = f.read()
                msg.add_attachment(
                    file_data,
                    maintype="application",
                    subtype="pdf",
                    filename=os.path.basename(file_path)
                )
                print(f"📎 已为 {recipient} 添加附件：{file_path}")
            except Exception as e:
                print(f"❌ 读取文件失败 {file_path}: {e}")
                continue

        # 发送邮件
        try:
            with smtplib.SMTP_SSL("smtp.qq.com", 465) as smtp:
                smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                smtp.send_message(msg)
            print(f"✅ 邮件已成功发送给：{recipient}")
        except Exception as e:
            print(f"❌ 发送给 {recipient} 失败：", e)


if __name__ == "__main__":
    run()
