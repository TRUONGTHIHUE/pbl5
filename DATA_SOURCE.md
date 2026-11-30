# Nguồn dữ liệu

- Dataset: **Student Performance**, UCI Machine Learning Repository, ID 320.
- Link trong đề: <https://archive.ics.uci.edu/dataset/320/student+performance>.
- File sử dụng: `student-mat.csv` — môn Toán.
- Kích thước kiểm chứng: 395 mẫu × 33 cột.
- SHA-256 của file đi kèm:
  `e47f9ee225e1ee6e69b7564e6dac7123e80b8486677fe111f351964cef5dec80`.
- DOI: <https://doi.org/10.24432/C5TG7T>.

File được đối chiếu bằng hai bản sao công khai độc lập: nội dung sau khi đọc CSV giống nhau
hoàn toàn, gồm cùng 395 dòng, 33 cột và giá trị. Chương trình còn kiểm tra cấu trúc trước khi chạy
để tránh dùng nhầm file môn Bồ Đào Nha (`student-por.csv`) hoặc một dataset đã bị chỉnh sửa.
