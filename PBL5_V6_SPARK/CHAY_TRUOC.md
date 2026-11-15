# Đăng ký máy quét và chạy demo — làm theo thứ tự

Bản này phát triển từ GitHub TRUONGTHIHUE/pbl5 commit 9a4993d và bộ V6 bạn gửi, không thay GitHub/Firebase live. Không cần Blaze/Functions khi dùng mặc định Spark.

1. Giải nén sang thư mục riêng không dấu cách. Mở gốc có main/, pc/, models/ trong VS Code.
2. Firebase Console -> Authentication -> Sign-in method -> bật Email/Password. Lấy Web API Key của đúng project quanlycuahang-afb59 từ Project settings -> General -> Web app config.
3. CMD ở gốc:
```
py -3.14 -m venv .venv314
.venv314\Scripts\python.exe -m pip install -r pc\requirements.txt
.venv314\Scripts\python.exe pc\register_scanner.py
```
Chỉ dùng tài khoản mới RIÊNG cho máy quét. Script hỏi và tự lấy UID Auth, lưu cấu hình; không tự cấp quyền. Nếu đã có tài khoản, dùng pc/provision_spark.py. Không đăng ký lại khi đã có config.
4. Ghi lại UID Auth máy quét script in ra. Trong Firestore tạo:
```
devices/UID_AUTH_MAY_QUET
  enabled: true (boolean)
stores/askccukcywOrZMT9dn6B/authorizedDevices/UID_AUTH_MAY_QUET
  enabled: true (boolean)
rfidStores/C79A0C03
  storeId: "askccukcywOrZMT9dn6B" (string)
```
Copy đúng ID cửa hàng của bạn từ Console. rfidStores nằm ở GỐC, không ở trong stores.
5. Sao lưu Rules hiện tại; đối chiếu mẫu firestore.spark.rules.example. Chưa có Rules website hiện tại để bảo đảm thay thế hoàn toàn. Không Publish mù quáng; gửi Rules để rà soát nếu chưa rõ. Không mở quyền công khai.
6. Sau khi Rules và quyền sẵn sàng:
```
.venv314\Scripts\python.exe pc\app.py --test-backend
.venv314\Scripts\python.exe pc\app.py --test-rfid C79A0C03
```
7. Board cần firmware PBL5_UNIFIED_V6 (main/idf_component.yml pin ESP-IDF ==5.5.5). Nếu chưa có, build/flash theo BAT_DAU_SPARK.md. Đóng monitor.
8. Thử Wi-Fi:
```
.venv314\Scripts\python.exe pc\app.py --port COM4 --wifi-only
```
Đúng cửa hàng + SSID + có IP mới đạt bước Wi-Fi. Đóng cửa sổ đó, chạy đầy đủ:
```
.venv314\Scripts\python.exe pc\app.py --port COM4
```
9. Thêm sản phẩm thật, barcode dạng string. Quét thẻ rồi quét barcode; kiểm tra sản phẩm đúng cửa hàng. Speech cần giọng tiếng Việt trong Windows System.Speech và loa/tai nghe. Chưa có voice thì vẫn dùng được GUI nhưng chưa đạt yêu cầu người mù.

Đọc BAT_DAU_SPARK.md để xử lý lỗi, Rules, âm thanh và giới hạn. Không cần chạy lệnh firebase deploy của bộ V6 cũ. Không gửi spark_config.json cho người khác.

## Cập nhật camera tự động
Chế độ mặc định `pc/app.py --port COM4`: camera tự mở sau khi RFID chọn đúng cửa hàng và ESP32 báo Wi-Fi có IP. YOLO tìm vùng mã, pyzbar giải mã; Python gửi barcode vào products của store hiện tại. Không cần gõ barcode. Ô nhập tay ẩn mặc định, chỉ mở bằng --manual-debug cho người phát triển. --wifi-only chỉ dành kiểm tra Wi-Fi và không mở camera.
Đổi thẻ hoặc mất kết nối làm tạm dừng camera, kết quả cũ không áp dụng sang store mới. Camera thật/model/giọng Windows vẫn phải thử trên máy người dùng.

## Cập nhật bắt buộc quét mới khi mở chương trình
Python giờ bỏ thông tin UID cũ ESP32 khôi phục trong RAM lúc kết nối. Mở app -> chưa chọn cửa hàng -> tháo thẻ cũ rồi quét mới -> mới lấy cửa hàng và mở camera. Cập nhật pc/app.py, pc/controller.py và pc/camera.py; không cần nạp lại ESP32 cho thay đổi này.
Nếu đổi thẻ mà UID không đổi: tháo hết thẻ ra khỏi đầu đọc, chờ 1-2 giây, đưa một thẻ vào; xem terminal RFID_SCAN. Nếu UID đổi nhưng lỗi Firebase: tạo mapping rfidStores/UID_MOI -> storeId đúng và grant của scanner trong authorizedDevices của cửa hàng đó.

## Hướng dẫn tay/camera mới
Đọc HUONG_DAN_TAY_CAMERA.md. Cài requirements-guide.txt nếu chọn giọng Việt online; chạy setup_hand_model.py để tải detector lòng bàn tay. Giữ nguyên đăng ký máy quét và Firebase. Mặc định âm thanh SAPI offline; dùng --speech-engine edge chỉ khi đồng ý TTS online và đã thử nghe bằng pc/test_voice.py.
