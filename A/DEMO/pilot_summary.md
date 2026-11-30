# PILOT REVIEW – TỔNG HỢP KẾT QUẢ

**Day 16 – Track A: Tìm thêm ảnh có người nhỏ bị bỏ sót**  


---

## 1. Mục tiêu

Tổng hợp kết quả rà soát thủ công trên lô ảnh Pilot nhằm xác định các trường hợp người nhỏ bị bỏ sót, phân biệt lỗi phát hiện với trường hợp khung chưa khớp hoặc nhãn chưa đủ căn cứ.

Các số liệu trong tài liệu chỉ phản ánh phạm vi lô Pilot đã rà soát, không đại diện cho toàn bộ bộ dữ liệu.

## 2. Tổng hợp số liệu Pilot Review

Theo bản tổng hợp Pilot Review hiện có:

| Chỉ số | Kết quả |
|---|---:|
| Số ảnh trong lô Pilot đã rà soát | 10 ảnh |
| Tổng số dòng review | 28 dòng |
| Số người nhỏ hợp lệ đã rà | 19 trường hợp |
| Số trường hợp bỏ sót thật | 14 trường hợp |
| Số trường hợp khung lệch | 1 trường hợp |
| Số trường hợp khớp | 4 trường hợp |
| Số trường hợp nhãn sai/chưa đủ căn cứ | 9 dòng |
| Số ảnh duy nhất có ghi nhận bỏ sót thật | 8 ảnh |

## 3. Phân loại kết quả review

Các trường hợp được ghi nhận trong Pilot Review được phân loại như sau:

- **Bỏ sót thật:** 14 trường hợp.
- **Khớp:** 4 trường hợp.
- **Khung lệch:** 1 trường hợp.
- **Nhãn sai/chưa đủ căn cứ:** 9 dòng.

Trong 28 dòng review, có 19 trường hợp được xác định là đối tượng nhỏ thuộc phạm vi đánh giá. Trong số đó, 14 trường hợp được ghi nhận là bỏ sót thật, 4 trường hợp khớp và 1 trường hợp khung lệch.

Các trường hợp chưa đủ căn cứ và không thuộc phạm vi được giữ riêng, không tự động tính vào số lỗi bỏ sót thật.

## 4. Tỷ lệ bỏ sót trong lô Pilot đã rà

Tỷ lệ được tính theo số trường hợp bỏ sót thật chia cho số người nhỏ hợp lệ đã rà:

\[
\text{Tỷ lệ bỏ sót Pilot}
=\frac{14}{19}\times100
\]

\[
\boxed{73.68\%}
\]

Kết quả này phản ánh tỷ lệ trường hợp bỏ sót thật trong số người nhỏ hợp lệ được rà soát ở lô Pilot.

**Đây không phải Recall, False Negative Rate (FNR) của mô hình trên toàn bộ bộ dữ liệu hoặc tỷ lệ bỏ sót của BDD100K/COCO.**

## 5. Số ảnh duy nhất có ghi nhận bỏ sót

Trong lô Pilot Review, các ảnh được ghi nhận có trường hợp bỏ sót thật gồm:

- `000000032941.jpg`
- `000000142472.jpg`
- `000000184324.jpg`
- `000000280710.jpg`
- `000000303818.jpg`
- `000000309391.jpg`
- `000000369812.jpg`
- `000000577932.jpg`

Tổng cộng có 8 ảnh duy nhất được ghi nhận có trường hợp bỏ sót thật trong bản tổng hợp Pilot hiện có.

Danh sách này phục vụ việc truy vết các trường hợp review và lựa chọn ảnh minh họa Demo.

## 6. Các ảnh được lựa chọn làm Demo

| STT | Image ID | Mục đích |
|---|---|---|
| 01 | `000000032941.jpg` | Minh họa ảnh có nhiều loại kết quả review |
| 02 | `000000142472.jpg` | Minh họa trường hợp bỏ sót thật |
| 03 | `000000369812.jpg` | Minh họa trường hợp rà soát và xác minh |

Các ảnh Demo được lựa chọn từ lô Pilot Review để minh họa quy trình kiểm tra và xác minh. Demo không thay thế kết quả thống kê tổng thể.

## 7. Hạn chế

- Lô Pilot chỉ gồm 10 ảnh.
- Kết quả review được thực hiện trong phạm vi dữ liệu đã kiểm tra.
- Kết quả chưa thể đại diện cho toàn bộ bộ dữ liệu.
- Các trường hợp nhãn sai, khung lệch hoặc chưa đủ căn cứ cần được phân biệt với bỏ sót thật.
- Số liệu cần được truy ngược và đối chiếu với `review.csv` gốc khi bàn giao.

## 8. Kết luận

Pilot Review ghi nhận 14 trường hợp bỏ sót thật trong 19 người nhỏ hợp lệ đã rà, tương ứng tỷ lệ 73.68% trong lô Pilot.

Có 8 ảnh duy nhất được ghi nhận có trường hợp bỏ sót thật. Các kết quả này được sử dụng để minh họa quá trình rà soát, xác minh thủ công và phân tích lỗi trong phạm vi thử nghiệm sơ bộ.

Kết quả Pilot là cơ sở tham khảo cho việc tiếp tục kiểm tra dữ liệu và hoàn thiện quy trình review, không được suy rộng thành hiệu năng của mô hình trên toàn bộ bộ dữ liệu.

---

**Người tổng hợp:** Nguyễn Trọng Hùng  
**Phần phụ trách:** Demo & Report  
**Day 16 – Track A**
