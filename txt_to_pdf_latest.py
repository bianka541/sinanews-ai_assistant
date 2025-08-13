# main.py（txt 转 pdf 部分）
import os
import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont


def run():
    """将 analysis_results 中当天的 txt 转换成 PDF"""
    # 注册中文字体
    pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))

    input_folder = "analysis_results"
    output_folder = "pdf_reports"
    os.makedirs(output_folder, exist_ok=True)

    current_date = datetime.datetime.now().strftime("%Y%m%d")
    print(f"📅 检测到最新日期为：{current_date}")

    converted_count = 0

    for filename in os.listdir(input_folder):
        if filename.endswith(".txt") and current_date in filename:
            txt_path = os.path.join(input_folder, filename)
            pdf_name = filename.replace(".txt", ".pdf")
            pdf_path = os.path.join(output_folder, pdf_name)

            with open(txt_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            cleaned_lines = []
            for line in lines:
                line = line.replace("###", "").replace("**", "").strip()
                if line:
                    cleaned_lines.append(line)

            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            styles = getSampleStyleSheet()
            style = ParagraphStyle(
                name='Chinese',
                parent=styles['Normal'],
                fontName='STSong-Light',
                fontSize=12,
                leading=20
            )

            story = []
            title = filename.replace(".txt", "")
            story.append(
                Paragraph(
                    title,
                    ParagraphStyle(
                        name='Title',
                        fontName='STSong-Light',
                        fontSize=16,
                        leading=22,
                        alignment=1
                    )
                )
            )
            story.append(Spacer(1, 20))

            for line in cleaned_lines:
                story.append(Paragraph(line, style))
                story.append(Spacer(1, 12))

            doc.build(story)
            print(f"✅ 已生成 PDF：{pdf_name}")
            converted_count += 1

    if converted_count == 0:
        print("⚠️ 没有找到符合条件的 TXT 文件，未生成任何 PDF。")


if __name__ == "__main__":
    run()
