# Kết quả kiểm tra bản Spark

- Python: 43 test chạy, 42 PASS, 1 SKIP (thiếu runtime tạo/giải mã ảnh thử ZBar). Gồm 9 test Spark mới và 2 test đăng ký tài khoản; các kiểm thử Spark dùng HTTP fake, không phải đăng nhập Firebase thật.
- Node logic V6: 23 PASS.
- C Wi-Fi policy: 14 assertion PASS; firmware host: 8 nhóm kịch bản PASS với API giả lập.
- Firestore Rules Emulator: 31 checks PASS bằng Java 21, firebase-tools, @firebase/rules-unit-testing. Không chạm dữ liệu live.
- Model SHA256: 92a2a556adccb585dd9a1b2f61706b6c66368fae98f6f970101bbab8ebbed66d, giống bộ gốc.
- Chưa build ESP-IDF 5.5.5, chưa flash board, chưa thử Windows speech hoặc live Auth/Firestore/camera/router.
- Chưa có full source website và Rules hiện tại để hợp nhất tự động.
- Các tài liệu V6 gốc trong docs/ được giữ để tham khảo, không chứng nhận bản Spark.

Rules cập nhật theo Rules website người dùng gửi: giữ get/list/create/update/delete của chủ và nhánh legacy uid, thêm scanner read. 31 kiểm tra Emulator đạt, gồm legacy migration, chặn tự cấp quyền và thu hồi quyền. Owner write products giữ hành vi cũ; barcode string vẫn phải kiểm tra khi nhập dữ liệu.

Cập nhật camera tự động: 45 test Python chạy, 44 PASS, 1 SKIP; hai test mới xác nhận camera chưa mở trước ready và loại khung hình đổi phiên trong inference bằng camera/model giả. GUI smoke đã thử chạy nhưng không có DISPLAY/Xvfb nên không thực hiện được; chi tiết camera_gui_attempt.txt. Chưa có camera/model inference thật trong môi trường này.

Cập nhật phiên RFID: 49 test Python chạy, 48 PASS, 1 SKIP. Thêm 4 test chống tự chọn cửa hàng khi mở app, yêu cầu quét vật lý mới, quét lại cùng UID và đổi UID sang cửa hàng mới. Sửa phía Python, firmware cũ V6 giữ nguyên. Kiểm thử bằng snapshot giả, chưa thử board thật ở môi trường sửa code.

## Camera guidance revision

- Python: 65 chạy, 64 PASS, 1 SKIP (synthetic ZBar optional runtime). Includes consensus, ambiguity, hand availability, direction/mirror geometry, guidance debounce, audio priority/session cancellation and barcode checksum tests. Camera/YOLO/hand values in unit tests are fake.
- Actual palm ONNX ran on CPU/OpenCV 4.14.0 against frames 0/10/30 of the public OpenCV Zoo demo GIF and a black image. Anchor table compared to upstream, model SHA verified. See palm_real_model_smoke.txt. Not a user webcam test.
- Edge TTS generated 26,352 bytes of MP3 for a generic Vietnamese test sentence in this cloud environment after loading the inherited cloud CA. No user data used; not a Windows speaker/playback check. Production uses verified TLS and explicit --speech-engine edge opt-in.
- No new training of barcode_best.pt. Actual YOLO accuracy/latency, Windows MP3 playback, orientation calibration and real blind-user interaction remain to be tested on user's laptop. Missing speech/model must not be interpreted as successful assistive operation.

Store welcome revision: 70 Python tests run, 69 PASS, 1 SKIP. Five new cases verify ready/auth gating, actual Firestore store name, no heartbeat/reconnect repetition, store changes and rescans. No Windows playback was performed in this revision.

Audio diagnostics revision: 73 Python tests run, 72 PASS, 1 SKIP. New MCI fake-API tests cover completion, numeric errors and cancellation/close. No actual Windows speaker/device was available. Read-only diagnose_audio.py now separates fixed-text TTS generation from MP3 playback and reports hand runtime/model availability.
