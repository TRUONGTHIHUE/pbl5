# Đối chiếu yêu cầu đề bài

| Yêu cầu của đề | Vị trí thực hiện | Kết quả kiểm tra |
|---|---|---|
| Chỉ dùng dữ liệu môn Toán | `student-mat.csv`, hàm `load_data` | Đúng: 395 × 33 |
| Mô tả số mẫu, feature, kiểu dữ liệu | Báo cáo mục 2.1; `dataset_features.csv` | Đầy đủ |
| Chia đúng 4 nhóm feature | Hằng `FEATURE_GROUPS` | Đúng nguyên danh sách đề |
| `pass` nếu `G3 >= 10`, ngược lại `fail` | `load_data` | Đúng: 265 pass, 130 fail |
| Categorical dùng chi-square | `association_analysis` | 12 feature categorical |
| Numeric dùng correlation/boxplot | `association_analysis`, `_plot_numeric_boxplots` | 11 feature numeric |
| Suy ra ý nghĩa kết quả | Báo cáo mục 2.3, 2.4 và 5 | Có giải thích, không chỉ đưa bảng |
| Chia 5 fold xoay vòng | `StratifiedKFold(n_splits=5, ...)` | 5 lượt/nhóm, 79 mẫu validation/lượt |
| Feature engineering | `make_pipeline` | One-hot categorical, MinMax numeric |
| SVM RBF | `SVC(kernel="rbf")` | Đúng |
| Grid C | `C_VALUES` | `{0.01, 0.1, 1, 10, 100}` |
| Grid gamma | `GAMMA_VALUES` | `{0.001, 0.01, 0.1, 1}` |
| ACC, Precision, Recall, F1 | `GridSearchCV` và các CSV kết quả | Đủ bốn chỉ số |
| Chọn C, gamma tối ưu | `refit="f1"` | Chọn theo F1 validation trung bình; báo cáo đủ chỉ số |
| Nhận xét 4 nhóm | Báo cáo mục 4 và 5 | Đầy đủ, có so với baseline |
| Kết luận và hướng phát triển | Báo cáo mục 6 | Đầy đủ |
| Báo cáo PDF và code, không nén khi nộp | PDF và `.py` nằm riêng trong ZIP | Giải nén trước khi nộp |

## Kiểm tra chức năng đã chạy

- 80 dòng kết quả grid: 4 nhóm × 20 tổ hợp.
- 20 dòng kết quả fold: 4 nhóm × 5 fold.
- Chạy lại hai lần cho cùng kết quả.
- Nhóm tốt nhất: Học tập, `C=10`, `gamma=0.01`, Accuracy `0.7215`, F1 `0.8237`.
- PDF: 12 trang A4, đọc được và có hình/bảng/chú thích.
