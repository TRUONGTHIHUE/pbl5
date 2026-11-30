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
    add_body(doc, "Bài này xây dựng mô hình dự đoán sinh viên qua môn Toán từ bốn nhóm thông tin: học tập, lối sống, gia đình và mối quan hệ. Đầu ra chỉ có hai lớp pass và fail nên đây là bài toán phân lớp nhị phân. Mô hình được sử dụng là SVM với RBF kernel.")
    add_body(doc, "Các bước em thực hiện gồm kiểm tra dữ liệu, tạo nhãn từ điểm G3, phân tích từng feature, tiền xử lý dữ liệu, tìm C và gamma bằng 5-fold cross-validation, sau đó so sánh kết quả của bốn nhóm feature. Kết quả được đánh giá bằng Accuracy, Precision, Recall, F1-score và ma trận nhầm lẫn.")
    add_body(doc, "Theo yêu cầu đề bài, dữ liệu chỉ lấy từ file môn Toán student-mat.csv. Hai cột G1 và G2 không thuộc bốn nhóm feature được chỉ định nên không được đưa vào mô hình. G3 chỉ dùng để tạo nhãn, không dùng làm đầu vào dự đoán.")

    add_heading(doc, "2. PHÂN TÍCH DỮ LIỆU", 1)
    add_heading(doc, "2.1. Nguồn và cấu trúc dữ liệu", 2)
    add_body(doc, "Dữ liệu sử dụng là Student Performance của UCI Machine Learning Repository. File student-mat.csv có 395 dòng và 33 cột. Sau khi kiểm tra bằng pandas, dữ liệu không có giá trị thiếu và không có dòng trùng.")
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
    add_body(doc, "Trong 395 mẫu có 265 mẫu pass và 130 mẫu fail. Lớp pass chiếm 67,09%, vì vậy dữ liệu bị lệch lớp. Nếu dự đoán tất cả mẫu là pass thì Accuracy đã đạt 67,09% và F1 của lớp pass khoảng 0,803. Do đó, khi đọc kết quả cần xem thêm Precision, Recall và ma trận nhầm lẫn, không chỉ dựa vào Accuracy hoặc F1.")

    add_heading(doc, "2.2. Bốn nhóm đặc trưng", 2)
    groups = [
        ["Học tập", "studytime, failures, schoolsup, famsup, paid, higher, internet, absences"],
        ["Lối sống", "freetime, goout, Dalc, Walc, health, activities"],
        ["Gia đình", "Medu, Fedu, Mjob, Fjob, famsize, Pstatus"],
        ["Mối quan hệ", "romantic, famrel, guardian"],
    ]
    add_table(doc, ["Nhóm", "Danh sách đặc trưng"], groups, widths=[4, 12], font_size=9)
    add_caption(doc, "Bảng 3. Phân nhóm đặc trưng theo yêu cầu đề bài")
    add_body(doc, "Các biến yes/no và biến định danh như Mjob, Fjob, guardian được xếp vào loại categorical. Các biến số đếm hoặc có thang điểm được xử lý ở dạng numeric. Categorical được kiểm định chi-square và one-hot encoding; numeric được phân tích tương quan và MinMax scaling.")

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
    add_body(doc, "Với ngưỡng α = 0,05, chỉ feature higher có p-value nhỏ hơn 0,05 (χ² = 8,353; p = 0,00385). Điều này cho thấy higher có liên hệ với nhãn pass/fail trong tập dữ liệu đang xét. Romantic, schoolsup và guardian có p-value gần 0,05 nhưng vẫn chưa đạt ngưỡng. Các feature còn lại chưa cho thấy mối liên hệ có ý nghĩa thống kê. Kết quả này chỉ thể hiện sự liên hệ, không chứng minh quan hệ nguyên nhân.")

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
    add_body(doc, "Failures có độ lớn tương quan cao nhất (r = -0,338; p < 0,001). Giá trị trung bình của failures ở nhóm fail là 0,692, trong khi nhóm pass là 0,158. Goout cũng có tương quan âm với nhãn (r = -0,183; p < 0,001). Medu và Fedu có tương quan dương nhưng hệ số nhỏ. Các feature numeric còn lại có p-value lớn hơn 0,05 nên chưa đủ cơ sở kết luận có liên hệ với nhãn.")

    add_heading(doc, "3. PHƯƠNG PHÁP XÂY DỰNG MÔ HÌNH SVM-RBF", 1)
    add_heading(doc, "3.1. Chia dữ liệu thành 5 fold", 2)
    add_body(doc, "Em sử dụng StratifiedKFold với 5 fold, shuffle=True và random_state=42. Ở mỗi lượt, một fold được dùng để validation và bốn fold còn lại dùng để train. Cách chia stratified giữ số mẫu pass/fail bằng nhau giữa các fold. Mỗi tập validation có 79 mẫu gồm 53 pass và 26 fail; tập train có 316 mẫu.")
    add_bullet(doc, "Lượt 1: fold 1 validation; fold 2–5 train.")
    add_bullet(doc, "Lượt 2: fold 2 validation; fold 1, 3–5 train.")
    add_bullet(doc, "Tiếp tục xoay vòng đến khi mỗi fold đã làm validation đúng một lần.")

    add_heading(doc, "3.2. Feature engineering không gây rò rỉ dữ liệu", 2)
    add_body(doc, "Mỗi nhóm feature dùng một Pipeline gồm ColumnTransformer và SVC. OneHotEncoder chuyển các giá trị categorical thành các cột nhị phân. MinMaxScaler chuẩn hóa các feature numeric. Encoder và scaler được fit trên tập train của từng fold, sau đó mới áp dụng cho validation để tránh rò rỉ dữ liệu.")
    add_bullet(doc, "Categorical: one-hot encoding, handle_unknown='ignore'.")
    add_bullet(doc, "Numeric: MinMax scaling về khoảng quan sát được trong train.")
    add_bullet(doc, "Mô hình: SVC(kernel='rbf'), không tự thêm class_weight vì đề bài không yêu cầu.")

    add_heading(doc, "3.3. Grid search và tiêu chí đánh giá", 2)
    add_body(doc, "Grid search chạy 20 tổ hợp cho mỗi nhóm với C ∈ {0,01; 0,1; 1; 10; 100} và gamma ∈ {0,001; 0,01; 0,1; 1}. Tổng số lượt fit là 4 nhóm × 20 tổ hợp × 5 fold = 400. Chương trình tính Accuracy, Precision, Recall và F1-score cho từng tổ hợp. Cặp tham số có F1 validation trung bình cao nhất được chọn để refit. Cụm 'ACC, PR, PR, F1-score' trong đề được hiểu là Accuracy, Precision, Recall và F1-score.")
    add_body(doc, "Tham số C quy định mức phạt đối với mẫu phân lớp sai. Gamma quy định mức ảnh hưởng của điểm dữ liệu trong RBF kernel. Việc thử các giá trị bằng grid search giúp chọn tham số dựa trên validation thay vì chọn theo kết quả train.")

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
    add_body(doc, "Nhóm học tập cho kết quả cao nhất với C = 10, gamma = 0,01, Accuracy = 0,722 và F1 = 0,824. Accuracy của nhóm này cao hơn baseline khoảng 5,1 điểm phần trăm. Trong phần phân tích feature, failures và higher cũng là hai biến có kết quả nổi bật và đều thuộc nhóm học tập.")
    add_body(doc, "Ba nhóm còn lại có Accuracy từ 0,671 đến 0,678, gần với baseline 0,671. Riêng nhóm gia đình dự đoán cả 395 mẫu là pass, do đó Recall của lớp pass bằng 1 nhưng TN bằng 0. Vì vậy Recall hoặc F1 cao ở đây chủ yếu do lớp pass chiếm đa số, không có nghĩa mô hình phân biệt tốt hai lớp.")
    add_body(doc, "Các số trong bảng được đọc từ outputs/svm_group_summary.csv. Khi so sánh với kết quả in trên Terminal, các giá trị C, gamma, Accuracy, Precision, Recall, F1-score, TN, FP, FN và TP đều trùng nhau.")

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
    add_body(doc, "Mô hình của nhóm học tập dự đoán đúng 28/130 mẫu fail và 257/265 mẫu pass. Có 102 mẫu fail bị dự đoán thành pass. Vì vậy mô hình này tốt nhất trong bốn nhóm nhưng vẫn chưa nhận diện tốt sinh viên có nguy cơ không qua môn. Ma trận của ba nhóm còn lại cũng cho thấy mô hình nghiêng nhiều về lớp pass.")

    add_heading(doc, "5. THẢO LUẬN", 1)
    add_heading(doc, "5.1. Mức độ liên quan của bốn nhóm", 2)
    add_body(doc, "Kết quả cho thấy nhóm học tập chứa nhiều thông tin dự đoán hơn ba nhóm còn lại. Trong nhóm này, failures có tương quan âm rõ nhất và higher có p-value chi-square nhỏ hơn 0,05. Tuy nhiên mức tăng Accuracy so với baseline chỉ khoảng 5,1 điểm phần trăm.")
    add_body(doc, "Trong nhóm lối sống, goout có ý nghĩa khi phân tích riêng nhưng mô hình của cả nhóm gần như dự đoán lớp pass. Medu và Fedu của nhóm gia đình chỉ có tương quan dương yếu, còn mô hình nhóm gia đình cho kết quả giống dự đoán lớp đa số. Nhóm mối quan hệ cũng chỉ tăng Accuracy rất ít so với baseline.")

    add_heading(doc, "5.2. Hạn chế", 2)
    add_bullet(doc, "Dataset chỉ có 395 mẫu và tỷ lệ pass/fail không cân bằng.")
    add_bullet(doc, "Siêu tham số và kết quả được tính trên cùng 5-fold theo yêu cầu đề bài. Nested cross-validation có thể được dùng nếu cần đánh giá chặt chẽ hơn.")
    add_bullet(doc, "F1 hiện được tính cho lớp pass nên dễ cao khi mô hình nghiêng về lớp đa số. Có thể bổ sung macro-F1, balanced accuracy và specificity.")
    add_bullet(doc, "Chi-square và correlation chỉ xem từng feature riêng lẻ, không chứng minh quan hệ nguyên nhân.")
    add_bullet(doc, "G1 và G2 không được sử dụng vì không nằm trong bốn nhóm feature của đề.")

    add_heading(doc, "6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", 1)
    add_body(doc, "Qua quá trình thử nghiệm, nhóm học tập đạt kết quả tốt nhất với C = 10, gamma = 0,01, Accuracy = 0,722 và F1 = 0,824. Kết quả này phù hợp với phần phân tích dữ liệu vì failures và higher đều thuộc nhóm học tập và có mối liên hệ đáng chú ý với nhãn. Ba nhóm còn lại có kết quả gần baseline nên chưa thể hiện khả năng phân biệt pass/fail khi sử dụng riêng.")
    add_body(doc, "Mô hình vẫn dự đoán nhầm nhiều mẫu fail thành pass. Nếu tiếp tục phát triển, em sẽ thử class_weight='balanced' hoặc resampling, đánh giá thêm macro-F1 và balanced accuracy, kết hợp bốn nhóm feature trong cùng một mô hình, sau đó so sánh SVM với Logistic Regression, Random Forest và XGBoost.")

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

    add_body(doc, "Bài nộp kèm theo file svm_student_performance.py, student-mat.csv và requirements.txt. Thư mục outputs lưu kết quả kiểm định, kết quả từng fold, toàn bộ grid search và các hình được sử dụng trong báo cáo.")

    # Footer và số trang
    for sec in doc.sections:
        footer = sec.footer.paragraphs[0]
        footer.text = "Bài tập lớn số 3 — SVM dự đoán sinh viên qua môn | Trang "
        add_page_number(footer)

    doc.save(REPORT_PATH)
    print(REPORT_PATH)


if __name__ == "__main__":
    build_report()
