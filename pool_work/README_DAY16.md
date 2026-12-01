# Day 16 · Đề A · 90 ảnh đối chứng

**90 ảnh mới từ COCO 2017 val, 728 nhãn bbox người không thuộc crowd, 258 nhãn người nhỏ.** Đây là ảnh ứng viên, không phải lỗi đã xác minh. Mỗi ảnh có ít nhất một bbox `person` cao không quá 5% chiều cao ảnh gốc. `person` của COCO có thể bao gồm người đi xe hoặc người ngồi trong xe; chỉ tính người đi bộ hợp lệ khi Quang xác minh. Ảnh được lọc theo mô tả và rà cảnh đường phố, vỉa hè hoặc khu vực giao thông/công cộng liền kề; không đại diện riêng cho đường Việt Nam. Không có ảnh nào thuộc pilot. Đã rà trùng ID, SHA-256 và lọc gần trùng bằng dHash (không thay cho scene ID xác thực).

## File nào dùng ở đâu?

- `images/` + `people_gt.csv`: đầu vào mới cho Trại, cùng cấu trúc cột pilot, bbox theo pixel ảnh gốc. Có cả hộp người lớn để ghép 1–1 trước khi tính người nhỏ.
- `sources.csv`: URL gốc, giấy phép từng ảnh theo COCO, tài khoản/tên ảnh Flickr nếu mở được, dấu kiểm hiện tại và checksum. Có cả 10 dòng ảnh dev cũ để tra nguồn, không có 10 JPEG cũ trong ZIP.
- `submission_support/data_manifest.csv`: bản đã điền theo tiêu đề cột của `A/data_manifest.csv`. Giữ nguyên cột; nhóm xác nhận quyền sử dụng rồi đưa vào `A/`. Các dòng pool có giấy phép phi thương mại hoặc rộng hơn ghi trong COCO; trạng thái dùng chỉ cho bài lab phi thương mại theo thông tin nguồn, không phải phê duyệt đăng công khai. Tất cả `share_allowed=review`, kể cả ảnh pilot. Không đưa ảnh gốc, ZIP hoặc ảnh overlay lên repo công khai khi chưa kiểm quyền và ghi nguồn/credit đúng giấy phép. Với BY-SA và BY-NC-SA, kiểm tra thêm điều kiện chia sẻ ảnh đã chỉnh sửa.
- `submission_support/submission.draft.json`: cấu hình đề xuất, chưa phải bài nộp. Dùng điền `A/submission.json` khi nhóm chốt mã nhóm, K, ngưỡng và phương pháp; không ghi `completed` trước khi có bằng chứng.
- `submission_support/day16_score.py`: chốt hai danh sách, xuất bảng review và tính kết quả sau khi có xác minh. Không chạy detector và không tự đánh dấu ca đúng.

## Làm tiếp

1. Dũng giữ **10 ảnh cũ = dev, 90 ảnh mới = pool đã có nhãn**. Kiểm quyền trước khi chốt pool. Nếu môn học yêu cầu giả lập kho chưa gán nhãn thì **không** dùng lô đã lọc bằng GT này để lập kho giả lập; phương pháp dưới đây dành cho kho đã gán nhãn.
2. Trại giải nén ZIP vào thư mục riêng, chạy từ thư mục gốc repo, ví dụ PowerShell (đổi đường dẫn `D:\Day16\pool90` theo máy). Dùng môi trường Ultralytics của pilot, giữ cùng model, confidence và IoU. Dùng `--run-predict` để tránh coi file dự đoán thiếu là ảnh không có người:
   ```powershell
   $pool = "D:\Day16\pool90"
   python pilot_work/run_trai_pipeline.py --images-dir "$pool/images" --gt-csv "$pool/people_gt.csv" --run-predict --imgsz 640 --conf 0.25 --iou-thres 0.50 --out-csv "$pool/candidates_pool.csv" --overlay-dir "$pool/overlays" --config-log "$pool/run_config_pool.txt"
   python "$pool/submission_support/day16_score.py" lock --manifest "$pool/submission_support/data_manifest.csv" --gt "$pool/people_gt.csv" --candidates "$pool/candidates_pool.csv" --k 10 --seed 16 --out "$pool/review"
   ```
   Chọn cùng 10 ảnh: ngẫu nhiên với seed 16 và top 10 theo số bbox người nhỏ chưa khớp (hòa thì theo ID). Lỗi chạy ảnh phải được sửa rồi chạy lại trước khi chốt.
3. Quang chỉ nhận `review/review_images.csv` và ảnh overlay, không cần xem bảng xếp hạng. Điền `verified=true` nếu có ít nhất một người đi bộ nhỏ bị bỏ sót thật; nếu đã kiểm toàn bộ ảnh và không có, điền `false`. Người đi xe, nhãn không rõ hoặc khung đã phát hiện nhưng lệch không tự tính là bỏ sót thật. Ghi vị trí minh chứng trong `reference` cho cả true và false; có thể dùng một nhật ký review chỉ rõ từng ID.
4. Hùng tính kết quả và chép `review/selected.csv` vào `A/evidence/selected.csv`:
   ```powershell
   python "$pool/submission_support/day16_score.py" score --locked "$pool/review/locked_lists.csv" --review "$pool/review/review_images.csv" --out "$pool/review"
   ```
   Báo số ảnh có lỗi thật / K cho cả hai cách và chênh lệch điểm phần trăm. Ảnh trùng giữa hai danh sách chỉ cần xác minh một lần nhưng được tính cho cả hai cách.

## Trước khi nộp repo

- `A/submission.json`: mã nhóm, pool, protocol, K, định nghĩa lỗi, phiên bản detector, confidence, IoU, seed, trạng thái thật.
- `A/data_manifest.csv`: nguồn/quyền và phân vai dữ liệu; mọi mẫu trong `selected.csv` phải thuộc pool.
- `A/evidence/selected.csv`: hai phương pháp, K dòng mỗi phương pháp, rank bắt đầu từ 1, xác minh và minh chứng thật.
- Hoàn thiện khung báo cáo trong `A/README.md` hoặc dẫn rõ đến `A/report.md`, kèm lệnh chạy lại, bảng đối chứng, phân tích một ca sai/giới hạn và đóng góp. Có ít nhất 3 ảnh minh họa được phép chia sẻ; kiểm lại nguồn/quyền của 3 ảnh pilot sẵn có và bổ sung minh họa pool nếu cần. Theo yêu cầu Lab Coach, nộp link repo hoặc notebook người chấm mở được.
- Không dùng số pilot 14/19 (đếm theo người) hoặc 8/10 (ảnh pilot) làm kết quả đối chứng trên pool.

Nguồn chính: https://cocodataset.org/#download · Dữ liệu bbox và captions: annotations_trainval2017.zip của COCO. ZIP này không có trọng số hay ảnh dự đoán.

## Nguồn cho ba ảnh demo đang có trong repo

Các trang gốc sau mở được và giấy phép hiển thị khớp COCO. Khi dùng overlay, ghi rõ nhóm đã thêm khung/ghi chú; hai ảnh BY-SA cần giữ điều kiện chia sẻ tương ứng. Nhóm vẫn kiểm quyền chia sẻ trước khi nộp.

- 000000032941.jpg: [Damaged Traffic Light - Junction of High Road & White Hart Lane](https://www.flickr.com/photos/alanstanton/8224728949/), Flickr **alanstanton**, [giấy phép](https://creativecommons.org/licenses/by-sa/2.0/).
- 000000142472.jpg: [Golders Green Road, Golders Green - shops](https://www.flickr.com/photos/ell-r-brown/7871818696/), Flickr **ell-r-brown**, [giấy phép](https://creativecommons.org/licenses/by/2.0/).
- 000000369812.jpg: [Newlon - Somebody waived the rules?](https://www.flickr.com/photos/alanstanton/7098368435/), Flickr **alanstanton**, [giấy phép](https://creativecommons.org/licenses/by-sa/2.0/).

Ảnh pilot 000000098392.jpg có giấy phép hiện hiển thị trên Flickr khác với metadata COCO; manifest để `excluded/review` cho lần bàn giao này, không ảnh hưởng pool 90.
