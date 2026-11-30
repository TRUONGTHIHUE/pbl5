"""Bổ sung nhận xét chi tiết cho năm hình trong báo cáo SVM hiện có."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.shared import Cm, Pt


ANALYSES = [
    {
        "anchor": "Trong 395 mẫu có 265 mẫu pass",
        "remove_starts": [],
        "title": "Nhận xét và đánh giá Hình 1. ",
        "paragraphs": [
            "Tập dữ liệu gồm 265 mẫu pass (67,09%) và 130 mẫu fail (32,91%), tương ứng khoảng 2,04 mẫu pass cho mỗi mẫu fail. Phân bố này cho thấy hai lớp không cân bằng, nhưng lớp fail vẫn chiếm gần một phần ba nên chưa phải trường hợp mất cân bằng cực đoan.",
            "Nếu luôn dự đoán pass, mô hình đã đạt Accuracy 67,09% và F1 của lớp pass xấp xỉ 0,803 mà không nhận diện được mẫu fail nào. Vì vậy, Accuracy hoặc F1 cao chưa đủ chứng minh mô hình phân loại tốt. Kết quả cần được đọc đồng thời với Precision, Recall, số TN/FP/FN/TP và khả năng nhận diện lớp fail.",
            "Việc sử dụng StratifiedKFold là phù hợp vì mỗi fold giữ 53 mẫu pass và 26 mẫu fail trong tập validation. Cách chia này giúp các fold có phân bố nhãn tương đương và hạn chế sai lệch do một fold chứa quá ít mẫu fail.",
        ],
    },
    {
        "anchor": "Với ngưỡng α = 0,05, chỉ feature higher",
        "remove_starts": [],
        "title": "Nhận xét và đánh giá Hình 2. ",
        "paragraphs": [
            "Biến higher tạo ra chênh lệch rõ nhất: nhóm có ý định học lên cao đạt tỷ lệ pass 68,8% (375 mẫu), trong khi nhóm không có ý định học lên cao chỉ đạt 35,0% (20 mẫu). Chênh lệch 33,8 điểm phần trăm phù hợp với kết quả chi-square χ² = 8,353 và p = 0,00385, cho thấy higher có liên hệ thống kê với nhãn trong tập dữ liệu này.",
            "Một số biến khác có chênh lệch tỷ lệ pass nhưng chưa đạt mức ý nghĩa 5%. Cụ thể, romantic=no đạt 70,3% và romantic=yes đạt 60,6%; schoolsup=no đạt 68,9% và schoolsup=yes đạt 54,9%; guardian=father, mother và other lần lượt đạt 72,2%, 67,4% và 50,0%. P-value của các biến này nằm khoảng 0,067–0,070 nên chưa đủ cơ sở kết luận có liên hệ thống kê ở ngưỡng α = 0,05.",
            "Kết quả schoolsup không được hiểu là hỗ trợ của trường làm giảm khả năng qua môn, vì học sinh yếu có thể là nhóm được nhận hỗ trợ nhiều hơn. Tương tự, nhóm guardian=other chỉ có 32 mẫu nên tỷ lệ 50,0% có độ bất định lớn. Biến activities có hai tỷ lệ gần nhau, 66,5% và 67,7%, đồng thời p = 0,889; đây là trường hợp hình và kiểm định đều không cho thấy khác biệt đáng kể.",
        ],
    },
    {
        "anchor": "Failures có độ lớn tương quan cao nhất",
        "remove_starts": [],
        "title": "Nhận xét và đánh giá Hình 3. ",
        "paragraphs": [
            "Failures là feature numeric phân tách hai lớp rõ nhất. Giá trị trung bình ở nhóm fail là 0,692, cao hơn nhiều so với 0,158 ở nhóm pass; hệ số r = -0,338 với p < 0,001. Dấu âm cho biết số lần trượt trước đây tăng thì xác suất thuộc lớp pass có xu hướng giảm. Tuy nhiên, trung vị của cả hai nhóm đều bằng 0 và hai phân bố vẫn chồng lấn, nên failures không thể tự quyết định nhãn.",
            "Goout có trung bình 3,400 ở nhóm fail và 2,966 ở nhóm pass, với r = -0,183 và p < 0,001. Mức chênh lệch này nhỏ hơn failures và trung vị của cả hai nhóm đều bằng 3, do đó goout chỉ cung cấp tín hiệu yếu. Medu và Fedu có tương quan dương yếu: trung bình Medu của fail/pass là 2,569/2,838; Fedu là 2,354/2,604. Boxplot của hai biến vẫn chồng lấn đáng kể.",
            "Absences có cùng trung vị bằng 4 ở cả hai lớp nhưng trung bình fail/pass lần lượt là 6,762 và 5,192. Một số ngoại lệ lớn, tối đa 75 buổi ở lớp fail và 54 buổi ở lớp pass, làm giá trị trung bình tăng; p = 0,067 nên chưa đạt ngưỡng 5%. Studytime cũng có trung vị bằng 2 ở hai lớp và p = 0,139. Vì vậy, các boxplot cần được đọc cùng hệ số tương quan và p-value, không kết luận chỉ dựa trên vị trí trung bình hoặc một số điểm ngoại lệ.",
        ],
    },
    {
        "anchor": "Nhóm học tập cho kết quả cao nhất",
        "remove_starts": ["Ba nhóm còn lại có Accuracy"],
        "title": "Nhận xét và đánh giá Hình 4. ",
        "paragraphs": [
            "Nhóm học tập đạt kết quả cao nhất với Accuracy = 0,7215, Precision = 0,7159, Recall = 0,9698 và F1 = 0,8237. Accuracy cao hơn baseline dự đoán toàn bộ là pass khoảng 5,06 điểm phần trăm. Kết quả này phù hợp với phân tích đơn biến vì failures và higher, hai feature nổi bật nhất, đều thuộc nhóm học tập.",
            "Tuy vậy, Recall 0,9698 và F1 0,8237 đang được tính cho lớp pass. Từ ma trận nhầm lẫn, độ nhận diện lớp fail chỉ đạt 28/130 = 21,54%; balanced accuracy của nhóm học tập xấp xỉ 59,26%. Do đó, mô hình có cải thiện so với baseline nhưng vẫn thiên mạnh về dự đoán pass.",
            "Ba nhóm còn lại gần như không vượt baseline: lối sống đạt Accuracy 0,6734; mối quan hệ đạt 0,6785; gia đình đạt 0,6709. F1 của ba nhóm đều xấp xỉ 0,803 vì lớp pass chiếm đa số, không phải vì mô hình phân biệt tốt hai lớp. Đặc biệt, nhóm gia đình dự đoán toàn bộ 395 mẫu là pass nên Recall lớp pass bằng 1 nhưng khả năng nhận diện lớp fail bằng 0.",
            "Các chỉ số là dự đoán ngoài fold (OOF), nghĩa là mỗi mẫu được dự đoán bởi mô hình không dùng chính mẫu đó để huấn luyện trong fold tương ứng. Vì vậy, kết quả phản ánh khả năng validation tốt hơn chỉ số tính trực tiếp trên tập train, nhưng vẫn chưa thay thế đánh giá trên một tập test độc lập.",
        ],
    },
    {
        "anchor": "Mô hình của nhóm học tập dự đoán đúng 28/130",
        "remove_starts": [],
        "title": "Nhận xét và đánh giá Hình 5. ",
        "paragraphs": [
            "Nhóm học tập có TN = 28, FP = 102, FN = 8 và TP = 257. Mô hình nhận diện đúng 257/265 mẫu pass nhưng chỉ nhận diện đúng 28/130 mẫu fail. Sai số lớn nhất là 102 trường hợp fail bị dự đoán thành pass; đây là loại sai số cần chú ý nếu mô hình được dùng để phát hiện sớm sinh viên có nguy cơ không qua môn.",
            "Nhóm lối sống chỉ nhận diện đúng 2/130 mẫu fail; nhóm mối quan hệ nhận diện đúng 9/130; nhóm gia đình không nhận diện đúng mẫu fail nào. Các ma trận này giải thích vì sao Recall và F1 của lớp pass vẫn cao trong khi Accuracy gần baseline: mô hình chủ yếu chọn lớp chiếm đa số.",
            "Nếu mục tiêu thực tế là cảnh báo sinh viên có nguy cơ fail, cần ưu tiên cải thiện Recall của lớp fail thay vì chỉ tối đa F1 của lớp pass. Các hướng phù hợp gồm class_weight='balanced', resampling, chọn tiêu chí macro-F1 hoặc balanced accuracy khi grid search và đánh giá thêm specificity. Mọi thay đổi cần tiếp tục được thực hiện bên trong từng fold để tránh rò rỉ dữ liệu.",
        ],
    },
]


def style_paragraph(paragraph: Paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.first_line_indent = Cm(1)
    paragraph.paragraph_format.line_spacing = 1.25
    paragraph.paragraph_format.space_after = Pt(4)
    for run in paragraph.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def replace_paragraph(paragraph: Paragraph, title: str, text: str) -> None:
    paragraph.clear()
    title_run = paragraph.add_run(title)
    title_run.bold = True
    paragraph.add_run(text)
    style_paragraph(paragraph)


def insert_after(paragraph: Paragraph, text: str) -> Paragraph:
    new_element = OxmlElement("w:p")
    paragraph._p.addnext(new_element)
    new_paragraph = Paragraph(new_element, paragraph._parent)
    new_paragraph.add_run(text)
    style_paragraph(new_paragraph)
    return new_paragraph


def remove_matching_paragraphs(document: Document, starts: list[str]) -> None:
    for paragraph in list(document.paragraphs):
        if any(paragraph.text.strip().startswith(prefix) for prefix in starts):
            element = paragraph._element
            element.getparent().remove(element)


def enhance(input_path: Path, output_path: Path) -> None:
    document = Document(input_path)

    for analysis in ANALYSES:
        remove_matching_paragraphs(document, analysis["remove_starts"])
        anchor = next(
            (paragraph for paragraph in document.paragraphs
             if paragraph.text.strip().startswith(analysis["anchor"])),
            None,
        )
        if anchor is None:
            raise ValueError(f"Không tìm thấy đoạn nhận xét: {analysis['anchor']}")

        first, *remaining = analysis["paragraphs"]
        replace_paragraph(anchor, analysis["title"], first)
        current = anchor
        for text in remaining:
            current = insert_after(current, text)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)
    print(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    enhance(args.input, args.output)


if __name__ == "__main__":
    main()
