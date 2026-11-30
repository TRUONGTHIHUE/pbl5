# Bài tập lớn số 3 — SVM dự đoán sinh viên qua môn

## File nộp chính

- `Bao_cao_SVM_du_doan_qua_mon.pdf`: báo cáo hoàn chỉnh.
- `svm_student_performance.py`: code phân tích và xây dựng mô hình.

`student-mat.csv` là dữ liệu môn Toán từ UCI Student Performance, được đặt cạnh code để chạy lại không phụ thuộc Internet.

Nguồn đề bài: <https://archive.ics.uci.edu/dataset/320/student+performance>.
Code kiểm tra bắt buộc CSV phải có đúng 395 mẫu, 33 cột, đúng tên cột, không thiếu dữ liệu,
không trùng dòng và điểm `G3` thuộc khoảng 0–20.

## Cách chạy

Trong CMD/PowerShell tại thư mục chứa các file:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe svm_student_performance.py
```

Các phiên bản trong `requirements.txt` có binary wheel cho Windows Python 3.14,
không cần cài Visual Studio hoặc tự biên dịch pandas. Nếu chạy bằng file BAT,
pip sẽ tự nâng cấp và chỉ cài các wheel có sẵn.

Kết quả chi tiết và hình ảnh được tạo trong thư mục `outputs`.

Trong VS Code, chọn **File → Open Folder**, mở thư mục này, chọn **Terminal → New Terminal**
rồi chạy ba lệnh trên. Trên Windows cũng có thể chạy `run_windows.bat`.

## Quy ước

- `pass = 1` nếu `G3 >= 10`, ngược lại `fail = 0`.
- 5-fold phân tầng, xáo trộn cố định với `random_state=42`.
- One-hot encoding chỉ được fit trên train của từng fold; MinMax scaling cũng chỉ fit trên train.
- Grid: `C = {0.01, 0.1, 1, 10, 100}` và `gamma = {0.001, 0.01, 0.1, 1}`.
- Chọn siêu tham số theo F1 validation trung bình; đồng thời báo cáo Accuracy, Precision, Recall và F1-score.
