# Hướng dẫn camera, bàn tay và âm thanh (bản thử nghiệm)

## Đã thay đổi gì?

- YOLO `barcode_best.pt` vẫn tìm vùng barcode; không được coi model đó là model nhận diện tay.
- Thêm MediaPipe Palm ONNX qua OpenCV DNN để tìm lòng bàn tay. Không cần cài package mediapipe nên tránh phụ thuộc wheel mediapipe của Python 3.14.
- Chưa có tay: nhắc đưa tay cầm sản phẩm vào khung. Tay lệch: hướng dẫn dịch vào giữa. Tay ở giữa nhưng chưa thấy barcode: yêu cầu xoay sản phẩm chậm, không đoán mặt có barcode đang ở đâu.
- Thấy vùng barcode nhưng ZBar chưa giải mã: nói rõ chưa đọc được, hướng dẫn giữ yên/lấy nét/đưa gần hơn tùy ảnh.
- Giải mã phải ổn định tối thiểu 3 quan sát, kéo dài ít nhất 0.2 giây trong cùng phiên cửa hàng. EAN-13/EAN-8/UPC-A được kiểm tra checksum. Không coi QR là barcode sản phẩm của luồng này.
- Có nhiều mã: không tự chọn mã đầu tiên; yêu cầu chỉ đưa một sản phẩm.
- Chỉ sau khi giải mã ổn định mới nói “Đã đọc được mã vạch. Đang tra thông tin sản phẩm.” Tìm được trong Firestore mới nói đã tìm thấy sản phẩm; mã không có trong cửa hàng thì báo không tìm thấy.
- Hướng dẫn được làm ổn định tối thiểu 0.6 giây và giới hạn nhịp, không phát theo từng khung hình. Câu hướng dẫn cũ bị hủy khi hướng mới xuất hiện; kết quả sản phẩm có ưu tiên cao hơn. Đổi cửa hàng/mất Wi-Fi làm bỏ khung hình, consensus và âm thanh phiên cũ.
- Ảnh hiển thị mặc định lật gương, còn giải mã trên ảnh gốc để không làm đảo mã. Hướng trái/phải tính theo ảnh gương cho người đứng đối diện camera. Người hỗ trợ phải kiểm tra thực tế hướng trước khi cho người mù dùng; vị trí đặt camera khác có thể đảo hướng. Có --no-mirror để tắt, nhưng phải hiệu chỉnh hướng lại.

## Cập nhật tại laptop

Đóng chương trình trước. Giữ nguyên pc/spark_config.json và .venv314; không đăng ký máy quét lại, không sửa Firebase/Rules, không nạp lại ESP32 cho bản sửa này.
Patch `updates/camera_hand_guidance.zip` chứa source mới và license, không chứa credentials/model tải sẵn. Giải nén patch vào GỐC dự án hiện tại có pc/, models/, main/, chấp nhận thay các file source trùng tên. Nó không có spark_config.json.

CMD ở gốc dự án:

```
.venv314\Scripts\python.exe -m pip install -r pc\requirements-guide.txt
.venv314\Scripts\python.exe pc\setup_hand_model.py
```

Model tay tải từ public OpenCV Zoo, commit cố định, kiểm tra SHA256 trước khi dùng (~3.9 MB). Mỗi máy chỉ cần tải một lần. Cần thấy HAND_MODEL_OK.

## Âm thanh tiếng Việt

### Offline: SAPI
Nếu Windows System.Speech có giọng vi-VN:
```
.venv314\Scripts\python.exe pc\test_voice.py --engine sapi
```
Nếu nghe rõ, chạy:
```
.venv314\Scripts\python.exe pc\app.py --port COM4
```

### Nếu máy chưa có giọng Việt: Edge TTS online (tùy chọn rõ ràng)
```
.venv314\Scripts\python.exe pc\test_voice.py --engine edge
```
Lựa chọn này gửi văn bản cần đọc (hướng dẫn/tên và thông tin sản phẩm) đến dịch vụ TTS Microsoft qua Internet. Không gửi hình camera, Wi-Fi password hoặc thông tin đăng nhập. Cần Internet và dịch vụ có thể không truy cập được tùy mạng. Không yêu cầu Blaze hoặc API key TTS, nhưng không bảo đảm dịch vụ ngoài luôn hoạt động. Không tắt kiểm tra TLS khi lỗi mạng/chứng chỉ.

Sau khi NGHE ĐƯỢC câu thử:
```
.venv314\Scripts\python.exe pc\app.py --port COM4 --speech-engine edge
```
COM4 là ví dụ; dùng COM thực tế. Nếu camera ở index 1, thêm --camera 1. Không dùng --wifi-only cho demo barcode. Người mù không nhập barcode; --manual-debug chỉ cho kỹ thuật viên.

## Trình tự thử trên thiết bị

1. Có người hỗ trợ bố trí camera cố định đối diện vị trí đặt tay/sản phẩm. Bật loa/tai nghe, kiểm tra nghe rõ trước.
2. Mở app, quét RFID để chọn đúng cửa hàng. Đợi ready, camera mở.
3. Để tay ngoài hình: kỳ vọng “Chưa thấy bàn tay”. Đưa tay vào trái/phải và kiểm tra hướng nói thực sự giúp tay dịch vào giữa.
4. Tay ở giữa nhưng mặt mã quay ra xa: kỳ vọng nhắc xoay chậm, không thông báo đã đọc mã.
5. Đưa mã nhỏ/lệch/mờ: kiểm tra từng hướng dẫn. Có mã đọc ổn định: nghe thông báo đọc được mã, rồi tên/giá sản phẩm của cửa hàng.
6. Hai mã cùng lúc: không tự tra mã đầu tiên. Đổi RFID giữa lúc quét: không đọc kết quả cửa hàng cũ.
7. Tắt mạng/loa: không được coi chức năng hỗ trợ người mù đã đạt. Việc giao diện hiển thị chữ không thay thế âm thanh.

## Giới hạn cần nói rõ khi demo

Đây là hướng dẫn đặt sản phẩm trước camera trong mô hình ESP32 + RC522 + laptop, không phải hệ thống dẫn đường/nhận diện vị trí an toàn. Phát hiện lòng bàn tay không chứng minh ai sở hữu bàn tay, người đó có mù hay tay đang cầm đúng sản phẩm. Tay có thể bị che khuất; barcode hợp lệ vẫn được phép đọc nếu detector tay bỏ sót. Mã nằm mặt sau/ngoài hình không thể khôi phục bằng YOLO: cần xoay sản phẩm. Chưa huấn luyện model mới và chưa có đánh giá người dùng mù thực tế.

Tải model bàn tay không làm sửa database. Các cửa hàng đã cấu hình tiếp tục dùng như cũ.

## Lời chào cửa hàng
Sau khi RFID được xác thực, đúng cửa hàng và ESP32 ready, phát: “Bạn đã đến cửa hàng STORE01. Chào mừng bạn đến cửa hàng STORE01. Vui lòng đưa tay cầm sản phẩm vào trước camera để tìm mã vạch.” Tên lấy từ storeName trên Firestore, không cố định STORE01. Ưu tiên lời chào trước kết quả barcode. Không chào lặp theo heartbeat hoặc Wi-Fi reconnect trong cùng lựa chọn thẻ; quét lại thẻ thật hoặc đổi cửa hàng sẽ có lời chào mới. Âm thanh phải hoạt động (SAPI vi-VN hoặc lựa chọn Edge online) mới nghe được.

## Khi không nghe âm thanh
Đóng app rồi chạy `.venv314\Scripts\python.exe pc\diagnose_audio.py --open-player`. Công cụ không đọc cấu hình Firebase hoặc hình webcam; nó kiểm tra model tay, gọi tiếng beep, tạo file MP3 với câu thử cố định qua Edge TTS, thử phát MCI và mở trình phát Windows. Gửi kết quả terminal thay vì chỉ ảnh GUI. File MP3 được giữ tại work/audio_diagnostic/test_vi.mp3 để thử riêng.
Đọc HAND_MODEL_MISSING/HAND_RUNTIME_ERROR và TTS_GENERATION_ERROR/PLAYBACK_ERROR để phân biệt model tay, tạo tiếng nói và phát loa. Khung xanh giữa hình là vùng căn giữa, không phải box nhận diện tay/khuôn mặt; lòng bàn tay được đánh dấu bằng box xanh dương khi detector sẵn sàng.
