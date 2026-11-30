"""Tạo báo cáo DOCX từ các kết quả đã sinh bởi svm_student_performance.py."""

from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
REPORT_PATH = ROOT / "Bao_cao_SVM_du_doan_qua_mon.docx"


def set_cell_text(cell, text, bold=False, size=9):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(str(text))
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def add_table(doc, headers, rows, widths=None, font_size=8.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[index], header, bold=True, size=font_size)
        shade_cell(table.rows[0].cells[index], "D9EAF7")
        if widths:
            table.rows[0].cells[index].width = Cm(widths[index])
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            set_cell_text(cells[index], value, size=font_size)
            if widths:
                cells[index].width = Cm(widths[index])
    doc.add_paragraph()
    return table


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.italic = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(10.5)


def add_picture(doc, filename, width, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(OUT / filename), width=Inches(width))
    add_caption(doc, caption)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    field_char1 = OxmlElement("w:fldChar")
    field_char1.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    field_char2 = OxmlElement("w:fldChar")
    field_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([field_char1, instruction, field_char2])


def add_heading(doc, text, level=1):
    heading = doc.add_heading(text, level=level)
    heading.paragraph_format.space_before = Pt(8)
    heading.paragraph_format.space_after = Pt(5)
    return heading


def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix and text.startswith(bold_prefix):
        p.add_run(bold_prefix).bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.15
    p.add_run(text)
    return p


def fmt_p(value):
    if value < 0.001:
        return f"{value:.2e}"
    return f"{value:.4f}"


def build_report():
    features = pd.read_csv(OUT / "dataset_features.csv")
    chi = pd.read_csv(OUT / "chi_square_results.csv")
    numeric = pd.read_csv(OUT / "numeric_association_results.csv")
    models = pd.read_csv(OUT / "svm_group_summary.csv")
    folds = pd.read_csv(OUT / "svm_fold_metrics.csv")

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.0)
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    for style_name, size, color in [
        ("Title", 20, "1F4E79"),
        ("Heading 1", 15, "1F4E79"),
        ("Heading 2", 13, "2F5597"),
        ("Heading 3", 12, "365F91"),
    ]:
        style = styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.bold = True

    # Trang bìa
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("TRƯỜNG: ........................................................\n").bold = True
    p.add_run("KHOA: ..........................................................\n")
    p.add_run("MÔN HỌC: HỌC MÁY").bold = True
    doc.add_paragraph("\n")
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("BÁO CÁO BÀI TẬP LỚN SỐ 3")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = RGBColor(31, 78, 121)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("DỰ ĐOÁN SINH VIÊN QUA MÔN\nDÙNG MÔ HÌNH SVM")
    run.bold = True
    run.font.size = Pt(18)
    doc.add_paragraph("\n\n")
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.LEFT
    info.paragraph_format.left_indent = Cm(5)
    info.add_run("Sinh viên thực hiện: ........................................\n")
    info.add_run("Mã số sinh viên: ............................................\n")
    info.add_run("Lớp: .............................................................\n")
    info.add_run("Giảng viên: .....................................................")
    doc.add_paragraph("\n\n\n")
    date = doc.add_paragraph("Đà Nẵng, ngày 30 tháng 11 năm 2026")
    date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    # Mục lục tóm tắt
    add_heading(doc, "MỤC LỤC", 1)
    toc_items = [
        "1. Giới thiệu và mục tiêu",
        "2. Phân tích dữ liệu",
        "3. Phương pháp xây dựng mô hình SVM-RBF",
        "4. Kết quả thực nghiệm",
        "5. Thảo luận",
        "6. Kết luận và hướng phát triển",
        "Tài liệu tham khảo",
    ]
    for item in toc_items:
        doc.add_paragraph(item)
    doc.add_page_break()

    add_heading(doc, "1. GIỚI THIỆU VÀ MỤC TIÊU", 1)
    add_body(doc, "Bài toán đặt ra là dự đoán một sinh viên có qua môn Toán hay không dựa trên bốn nhóm thông tin: học tập, lối sống, gia đình và mối quan hệ. Đây là bài toán phân lớp nhị phân. Mô hình được lựa chọn là Support Vector Machine với RBF kernel, phù hợp khi ranh giới giữa hai lớp có thể phi tuyến.")
    add_body(doc, "Các mục tiêu thực hiện gồm: (1) mô tả và kiểm tra dữ liệu; (2) gán nhãn theo điểm G3; (3) phân tích mối liên hệ giữa từng đặc trưng và nhãn; (4) xây dựng pipeline tiền xử lý không gây rò rỉ dữ liệu; (5) tìm C và gamma bằng 5-fold cross-validation; và (6) so sánh khả năng dự đoán của bốn nhóm đặc trưng.")
    add_body(doc, "Phạm vi: chỉ sử dụng dữ liệu môn Toán (student-mat.csv). Các điểm G1 và G2 không nằm trong bốn nhóm do đề bài quy định, vì vậy không được dùng để huấn luyện. Cách làm này cũng giúp đánh giá riêng ảnh hưởng của các nhóm đặc trưng xã hội và hành vi, thay vì dựa trực tiếp vào điểm các kỳ trước.")

    add_heading(doc, "2. PHÂN TÍCH DỮ LIỆU", 1)
    add_heading(doc, "2.1. Nguồn và cấu trúc dữ liệu", 2)
    add_body(doc, "Dữ liệu được lấy từ bộ Student Performance của UCI Machine Learning Repository do Paulo Cortez và Alice Maria Gonçalves Silva công bố. File môn Toán có 395 mẫu và 33 cột gốc. Dữ liệu không có giá trị thiếu và không có dòng trùng hoàn toàn.")
    add_table(doc, ["Thuộc tính", "Giá trị"], [
        ["Số mẫu", "395"],
        ["Số cột gốc", "33"],
        ["Giá trị thiếu", "0"],
        ["Dòng trùng", "0"],
        ["Nhãn", "pass nếu G3 ≥ 10; fail nếu G3 < 10"],
        ["Số pass", "265 (67,09%)"],
        ["Số fail", "130 (32,91%)"],
    ], widths=[5, 10], font_size=10)
    add_caption(doc, "Bảng 1. Thống kê tổng quát của dataset môn Toán")

    rows = []
    for _, row in features.iterrows():
        rows.append([row["feature"], row["dtype"], row["vai_tro"]])
    add_table(doc, ["Feature", "Kiểu dữ liệu", "Vai trò trong bài"], rows,
              widths=[4, 3, 9], font_size=7.7)
    add_caption(doc, "Bảng 2. Danh sách 33 cột gốc và vai trò sử dụng")
    add_picture(doc, "label_distribution.png", 5.7,
                "Hình 1. Phân bố nhãn pass/fail theo điểm G3")
    add_body(doc, "Dữ liệu lệch về lớp pass: cứ khoảng ba sinh viên thì có hai sinh viên qua môn. Vì vậy, chỉ nhìn Accuracy có thể gây hiểu nhầm. Một mô hình luôn dự đoán pass đã đạt Accuracy 67,09% và F1 của lớp pass khoảng 0,803. Báo cáo đồng thời Accuracy, Precision, Recall, F1-score và ma trận nhầm lẫn để phát hiện trường hợp này.")

    add_heading(doc, "2.2. Bốn nhóm đặc trưng", 2)
    groups = [
        ["Học tập", "studytime, failures, schoolsup, famsup, paid, higher, internet, absences"],
        ["Lối sống", "freetime, goout, Dalc, Walc, health, activities"],
        ["Gia đình", "Medu, Fedu, Mjob, Fjob, famsize, Pstatus"],
        ["Mối quan hệ", "romantic, famrel, guardian"],
    ]
    add_table(doc, ["Nhóm", "Danh sách đặc trưng"], groups, widths=[4, 12], font_size=9)
    add_caption(doc, "Bảng 3. Phân nhóm đặc trưng theo yêu cầu đề bài")
    add_body(doc, "Các biến yes/no và biến định danh (ví dụ Mjob, Fjob, guardian) được xem là categorical. Các biến số đếm hoặc thang thứ bậc được xử lý như numeric. Việc phân loại này quyết định phép kiểm định và phương pháp tiền xử lý ở các phần tiếp theo.")

    add_heading(doc, "2.2.1. Ý nghĩa của từng đặc trưng", 3)
    feature_meanings = {
        "Học tập": [
            ["studytime", "Thời gian dành cho việc học ngoài giờ học trên lớp"],
            ["failures", "Số lần học sinh từng bị trượt hoặc không đạt yêu cầu trong các môn học"],
            ["schoolsup", "Học sinh có nhận được hỗ trợ học tập bổ sung từ nhà trường hay không"],
            ["famsup", "Học sinh có nhận được sự hỗ trợ học tập từ gia đình hay không"],
            ["paid", "Học sinh có tham gia các lớp học thêm có trả phí hay không"],
            ["higher", "Học sinh có mong muốn tiếp tục học lên bậc học cao hơn hay không"],
            ["internet", "Học sinh có Internet tại nhà hay không"],
            ["absences", "Số buổi học sinh nghỉ học"],
        ],
        "Lối sống": [
            ["freetime", "Thời gian rảnh sau giờ học"],
            ["goout", "Tần suất đi chơi với bạn bè"],
            ["Dalc", "Mức độ sử dụng rượu bia vào các ngày trong tuần"],
            ["Walc", "Mức độ sử dụng rượu bia vào cuối tuần"],
            ["health", "Tình trạng sức khỏe hiện tại"],
            ["activities", "Học sinh có tham gia các hoạt động ngoại khóa hay không"],
        ],
        "Gia đình": [
            ["Medu", "Trình độ học vấn của mẹ"],
            ["Fedu", "Trình độ học vấn của bố"],
            ["Mjob", "Nghề nghiệp của mẹ"],
            ["Fjob", "Nghề nghiệp của bố"],
            ["famsize", "Quy mô gia đình (số thành viên)"],
            ["Pstatus", "Tình trạng chung sống của bố mẹ (cùng sống hoặc không cùng sống)"],
        ],
        "Mối quan hệ": [
            ["romantic", "Học sinh có đang trong một mối quan hệ tình cảm hay không"],
            ["famrel", "Mức độ hòa thuận, chất lượng mối quan hệ trong gia đình"],
            ["guardian", "Người giám hộ chính của học sinh (bố, mẹ hoặc người khác)"],
        ],
    }
    table_number = 4
    for group_name, meaning_rows in feature_meanings.items():
        add_table(doc, ["Feature", "Ý nghĩa"], meaning_rows,
                  widths=[4, 12], font_size=8.5)
        add_caption(doc, f"Bảng {table_number}. Ý nghĩa các feature thuộc nhóm {group_name.lower()}")
        table_number += 1

    add_heading(doc, "2.3. Phân tích đặc trưng categorical bằng chi-square", 2)
    chi_rows = []
    for _, row in chi.iterrows():
        chi_rows.append([
            row["feature"], f"{row['chi2']:.3f}", int(row["df"]), fmt_p(row["p_value"]),
            "Có" if row["significant_0_05"] else "Không",
            f"{row['min_pass_rate']:.1%}–{row['max_pass_rate']:.1%}",
        ])
    add_table(doc, ["Feature", "χ²", "df", "p-value", "Ý nghĩa 5%", "Khoảng tỷ lệ pass"],
              chi_rows, widths=[3.1, 2, 1.2, 2.4, 2.4, 3.5], font_size=7.8)
    add_caption(doc, "Bảng 8. Kết quả kiểm định chi-square giữa feature categorical và nhãn")
    add_picture(doc, "categorical_pass_rates.png", 6.4,
                "Hình 2. Tỷ lệ pass theo từng mức của feature categorical")
    doc.add_page_break()
    add_body(doc, "Tại mức ý nghĩa α = 0,05, chỉ biến higher có mối liên hệ có ý nghĩa thống kê với kết quả qua môn (χ² = 8,353; p = 0,00385). Nhóm mong muốn học lên cao có tỷ lệ pass lớn hơn rõ rệt. Romantic, schoolsup và guardian có p-value gần 0,05 nhưng chưa đủ bằng chứng để kết luận trong mẫu hiện tại. Các kết quả là phân tích đơn biến và chưa hiệu chỉnh cho việc thực hiện nhiều phép kiểm định, nên cần diễn giải thận trọng.")

    add_heading(doc, "2.4. Phân tích đặc trưng numeric", 2)
    num_rows = []
    for _, row in numeric.iterrows():
        num_rows.append([
            row["feature"], f"{row['point_biserial_r']:.3f}", fmt_p(row["p_value"]),
            "Có" if row["significant_0_05"] else "Không",
            f"{row['mean_fail']:.3f}", f"{row['mean_pass']:.3f}",
        ])
    add_table(doc, ["Feature", "r", "p-value", "Ý nghĩa 5%", "TB fail", "TB pass"],
              num_rows, widths=[3, 2, 2.4, 2.5, 2.4, 2.4], font_size=7.9)
    add_caption(doc, "Bảng 9. Tương quan point-biserial giữa feature numeric và nhãn")
    add_picture(doc, "numeric_boxplots.png", 6.4,
                "Hình 3. Boxplot của các feature numeric theo nhãn")
    add_body(doc, "Failures có tương quan âm mạnh nhất trong các biến được chọn (r = -0,338; p < 0,001): nhóm fail có số lần trượt trước đó trung bình 0,692, cao hơn nhóm pass (0,158). Goout cũng tương quan âm có ý nghĩa (r = -0,183; p < 0,001). Medu và Fedu có tương quan dương nhưng yếu. Các hệ số còn lại nhỏ và không có ý nghĩa thống kê ở mức 5%. Tương quan không đồng nghĩa với quan hệ nhân quả.")

    add_heading(doc, "3. PHƯƠNG PHÁP XÂY DỰNG MÔ HÌNH SVM-RBF", 1)
    add_heading(doc, "3.1. Chia dữ liệu thành 5 fold", 2)
    add_body(doc, "Dữ liệu được chia bằng StratifiedKFold gồm 5 fold, có xáo trộn với random_state = 42. Mỗi lượt sử dụng một fold làm validation và bốn fold còn lại làm train. Stratification giữ tỷ lệ pass/fail gần như bằng nhau giữa các fold. Mỗi fold validation có 79 mẫu, gồm 53 pass và 26 fail; train có 316 mẫu.")
    add_bullet(doc, "Lượt 1: fold 1 validation; fold 2–5 train.")
    add_bullet(doc, "Lượt 2: fold 2 validation; fold 1, 3–5 train.")
    add_bullet(doc, "Tiếp tục xoay vòng đến khi mỗi fold đã làm validation đúng một lần.")

    add_heading(doc, "3.2. Feature engineering không gây rò rỉ dữ liệu", 2)
    add_body(doc, "Với từng nhóm đặc trưng, một Pipeline được tạo gồm ColumnTransformer và SVC. OneHotEncoder xử lý biến categorical; MinMaxScaler đưa biến numeric về cùng thang đo. Toàn bộ encoder và scaler chỉ được fit trên phần train của từng fold rồi mới biến đổi validation. Cách này ngăn thông tin của validation lọt vào quá trình huấn luyện.")
    add_bullet(doc, "Categorical: one-hot encoding, handle_unknown='ignore'.")
    add_bullet(doc, "Numeric: MinMax scaling về khoảng quan sát được trong train.")
    add_bullet(doc, "Mô hình: SVC(kernel='rbf'), không tự thêm class_weight vì đề bài không yêu cầu.")

    add_heading(doc, "3.3. Grid search và tiêu chí đánh giá", 2)
    add_body(doc, "Grid search kiểm tra 20 tổ hợp cho mỗi nhóm: C ∈ {0,01; 0,1; 1; 10; 100} và gamma ∈ {0,001; 0,01; 0,1; 1}. Với bốn nhóm và năm fold, quá trình thực hiện 400 lượt fit. F1-score validation trung bình được dùng làm tiêu chí refit vì kết hợp Precision và Recall; Accuracy, Precision, Recall và F1-score đều được báo cáo. Trong đề có cụm 'ACC, PR, PR, F1-score'; báo cáo hiểu hai chữ PR lần lượt là Precision và Recall theo bộ chỉ số phân lớp nhị phân chuẩn.")
    add_body(doc, "C điều khiển mức phạt sai phân lớp: C lớn cố gắng khớp dữ liệu train chặt hơn. Gamma điều khiển phạm vi ảnh hưởng của mỗi điểm trong RBF kernel: gamma lớn tạo biên quyết định cục bộ hơn và có nguy cơ overfitting. Grid search giúp chọn cặp phù hợp trên validation thay vì tự chọn theo train.")

    add_heading(doc, "4. KẾT QUẢ THỰC NGHIỆM", 1)
    add_heading(doc, "4.1. Siêu tham số và kết quả tổng hợp", 2)
    model_rows = []
    for _, row in models.iterrows():
        model_rows.append([
            row["nhom"], f"{row['C_tot_nhat']:g}", f"{row['gamma_tot_nhat']:g}",
            f"{row['accuracy_oof']:.3f}", f"{row['precision_oof']:.3f}",
            f"{row['recall_oof']:.3f}", f"{row['f1_oof']:.3f}",
        ])
    add_table(doc, ["Nhóm", "C", "Gamma", "ACC", "Precision", "Recall", "F1"],
              model_rows, widths=[3.2, 1.5, 1.7, 2, 2.3, 2, 2], font_size=8.2)
    add_caption(doc, "Bảng 10. Cấu hình tốt nhất và chỉ số dự đoán ngoài fold (OOF)")
    add_picture(doc, "svm_group_comparison.png", 6.5,
                "Hình 4. So sánh bốn mô hình SVM-RBF theo nhóm đặc trưng")
    add_body(doc, "Nhóm học tập đạt kết quả tốt nhất với Accuracy 0,722 và F1 0,824, cao hơn baseline luôn dự đoán pass. Cặp C = 10 và gamma = 0,01 cho thấy biên quyết định có độ phức tạp vừa phải. Kết quả phù hợp với EDA: failures và higher là hai biến nổi bật, đều thuộc nhóm học tập.")
    add_body(doc, "Ba nhóm còn lại có Accuracy khoảng 0,671–0,678 và F1 khoảng 0,803, rất gần baseline. Recall cao không có nghĩa mô hình tốt: mô hình gia đình dự đoán toàn bộ 395 mẫu là pass, nên Recall lớp pass bằng 1 nhưng không phát hiện được sinh viên fail nào. Đây là lý do cần xem Precision và ma trận nhầm lẫn cùng với F1.")
    add_body(doc, "Các giá trị trong bảng được lấy từ chính lần chạy chương trình và file outputs/svm_group_summary.csv. Đối chiếu với Terminal cho thấy C, gamma, Accuracy, Precision, Recall, F1-score và bốn thành phần TN/FP/FN/TP hoàn toàn trùng khớp.")

    add_heading(doc, "4.2. Kết quả theo từng fold", 2)
    fold_rows = []
    for _, row in folds.iterrows():
        fold_rows.append([
            row["nhom"], int(row["fold"]), int(row["train_size"]), int(row["validation_size"]),
            f"{row['accuracy']:.3f}", f"{row['precision']:.3f}",
            f"{row['recall']:.3f}", f"{row['f1']:.3f}",
        ])
    add_table(doc, ["Nhóm", "Fold", "Train", "Valid", "ACC", "P", "R", "F1"],
              fold_rows, widths=[3, 1.2, 1.5, 1.5, 1.8, 1.8, 1.8, 1.8], font_size=7.2)
    add_caption(doc, "Bảng 11. Chỉ số validation của từng lượt xoay vòng")

    add_heading(doc, "4.3. Ma trận nhầm lẫn", 2)
    add_picture(doc, "confusion_matrices.png", 6.1,
                "Hình 5. Ma trận nhầm lẫn OOF của bốn nhóm")
    cm_rows = []
    for _, row in models.iterrows():
        cm_rows.append([row["nhom"], int(row["tn"]), int(row["fp"]), int(row["fn"]), int(row["tp"])])
    add_table(doc, ["Nhóm", "TN", "FP", "FN", "TP"], cm_rows,
              widths=[5, 2, 2, 2, 2], font_size=9)
    add_caption(doc, "Bảng 12. Số dự đoán đúng/sai tổng hợp từ các fold")
    add_body(doc, "Mô hình học tập nhận diện đúng 28/130 trường hợp fail và 257/265 trường hợp pass. Dù tốt nhất trong bốn nhóm, số false positive vẫn là 102, cho thấy mô hình còn bỏ sót nhiều sinh viên có nguy cơ không qua môn. Các nhóm còn lại hầu như nghiêng hoàn toàn về lớp pass.")

    add_heading(doc, "5. THẢO LUẬN", 1)
    add_heading(doc, "5.1. Mức độ liên quan của bốn nhóm", 2)
    add_body(doc, "Nhóm học tập có liên hệ rõ nhất với kết quả dự đoán. Failures phản ánh trực tiếp lịch sử học tập; higher phản ánh định hướng học lên; studytime, hỗ trợ học tập và absences bổ sung thông tin. Sự kết hợp này giúp mô hình vượt baseline nhưng mức cải thiện còn khiêm tốn.")
    add_body(doc, "Nhóm lối sống có goout liên quan có ý nghĩa ở phân tích đơn biến, nhưng toàn nhóm không cung cấp đủ tín hiệu để tách lớp tốt. Nhóm gia đình có Medu và Fedu tương quan yếu; mô hình của nhóm này suy biến thành dự đoán lớp đa số. Nhóm mối quan hệ cũng chỉ tạo cải thiện rất nhỏ so với baseline.")

    add_heading(doc, "5.2. Hạn chế", 2)
    add_bullet(doc, "Dataset nhỏ (395 mẫu) và lệch lớp; các chỉ số có thể thay đổi theo cách chia fold.")
    add_bullet(doc, "Lựa chọn siêu tham số và báo cáo trên cùng 5-fold CV phù hợp yêu cầu bài tập nhưng có thể hơi lạc quan. Nested cross-validation sẽ nghiêm ngặt hơn.")
    add_bullet(doc, "F1 của lớp pass có thể cao với mô hình dự đoán lớp đa số; cần thêm macro-F1, balanced accuracy hoặc specificity khi phát triển tiếp.")
    add_bullet(doc, "Phân tích chi-square/correlation là đơn biến và không chứng minh quan hệ nhân quả.")
    add_bullet(doc, "Bốn nhóm không chứa G1 và G2. Nếu mục tiêu thực tế là dự đoán chính xác nhất, hai điểm này có thể là tín hiệu mạnh nhưng dễ làm lu mờ mục tiêu phân tích nhóm.")

    add_heading(doc, "6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", 1)
    add_body(doc, "Bài tập đã hoàn thành pipeline từ mô tả dữ liệu, gán nhãn, phân tích feature, tiền xử lý, 5-fold cross-validation, grid search đến đánh giá SVM-RBF. Trong bốn nhóm, nhóm học tập cho kết quả tốt nhất với C = 10, gamma = 0,01, Accuracy = 0,722 và F1 = 0,824. Kết quả EDA và mô hình nhất quán khi failures và higher là các biến nổi bật.")
    add_body(doc, "Tuy vậy, khả năng phát hiện sinh viên fail còn hạn chế. Hướng phát triển gồm: dùng class_weight hoặc resampling; tối ưu macro-F1/balanced accuracy; thử nested CV; kết hợp bốn nhóm trong một mô hình; so sánh với Logistic Regression, Random Forest và XGBoost; phân tích SHAP/permutation importance; và thu thập thêm dữ liệu qua nhiều khóa học.")

    add_heading(doc, "TÀI LIỆU THAM KHẢO", 1)
    refs = [
        "[1] P. Cortez và A. M. G. Silva, “Using Data Mining to Predict Secondary School Student Performance,” 2008.",
        "[2] UCI Machine Learning Repository, Student Performance, dataset ID 320, DOI: 10.24432/C5TG7T.",
        "[3] C. Cortes và V. Vapnik, “Support-Vector Networks,” Machine Learning, 1995.",
        "[4] Scikit-learn documentation: SVC, Pipeline, ColumnTransformer và GridSearchCV.",
        "[5] ClassificationSVM_SV — tài liệu bài giảng SVM được cung cấp cùng đề bài.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    add_body(doc, "Code nộp kèm gồm file svm_student_performance.py, dataset student-mat.csv và requirements.txt. Hướng dẫn chạy nằm trong README.md; các file CSV ở thư mục outputs lưu toàn bộ grid search, chỉ số từng fold và kết quả kiểm định để có thể truy vết các con số trong báo cáo.")

    # Footer và số trang
    for sec in doc.sections:
        footer = sec.footer.paragraphs[0]
        footer.text = "Bài tập lớn số 3 — SVM dự đoán sinh viên qua môn | Trang "
        add_page_number(footer)

    doc.save(REPORT_PATH)
    print(REPORT_PATH)


if __name__ == "__main__":
    build_report()
