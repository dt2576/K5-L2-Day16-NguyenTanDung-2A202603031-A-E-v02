
# Day 16 – Đề A: Tìm thêm ảnh có người nhỏ bị bỏ sót

## 1. Vấn đề và nghiên cứu

### 1.1. Bối cảnh bài toán

Trong các bài toán phát hiện đối tượng bằng mô hình Object Detection, những đối tượng có kích thước nhỏ trong ảnh thường là một trong những trường hợp khó phát hiện. Khả năng phát hiện có thể bị ảnh hưởng bởi độ phân giải ảnh, khoảng cách đến camera, môi trường nền, mức độ che khuất và đặc điểm của mô hình.

Đối với bài toán phát hiện người (Pedestrian Detection), việc bỏ sót người có kích thước nhỏ có thể làm giảm khả năng phát hiện đầy đủ các đối tượng xuất hiện trong ảnh. Vì vậy, nhóm thực hiện Pilot nhằm khảo sát các trường hợp người nhỏ bị bỏ sót và tìm cách xác định những ảnh có khả năng chứa lỗi phát hiện để phục vụ quá trình kiểm tra dữ liệu.

### 1.2. Mục tiêu nghiên cứu

Pilot được thực hiện nhằm:

- Khảo sát khả năng phát hiện người của mô hình YOLO26n Detect trên tập ảnh thử nghiệm.
- Đối chiếu kết quả dự đoán của mô hình với Ground Truth (GT).
- Xác định và phân loại các trường hợp phát hiện đúng, bỏ sót thật, khung Bounding Box lệch và trường hợp nhãn chưa đủ căn cứ.
- Khảo sát khả năng sử dụng các ảnh có dấu hiệu lỗi phát hiện làm nguồn ứng viên cho quá trình tìm kiếm dữ liệu.
- Chuẩn bị các ảnh minh họa phục vụ trình bày kết quả Pilot.

### 1.3. Câu hỏi nghiên cứu

Pilot tập trung vào các câu hỏi:

- Mô hình có bỏ sót những người có kích thước nhỏ trong ảnh hay không?
- Những trường hợp bỏ sót có thể được nhận diện thông qua việc đối chiếu Prediction với Ground Truth như thế nào?
- Việc rà soát các ảnh có dấu hiệu lỗi phát hiện có thể hỗ trợ quá trình lựa chọn ảnh ứng viên hay không?
- Những hạn chế nào cần được xem xét trước khi mở rộng thử nghiệm trên tập dữ liệu lớn hơn?

### 1.4. Giả thuyết và hướng tiếp cận

Nhóm giả định rằng những ảnh có dấu hiệu bất thường giữa kết quả dự đoán của mô hình và Ground Truth có thể được sử dụng làm nguồn ứng viên để rà soát các trường hợp người nhỏ bị bỏ sót.

Hướng tiếp cận của Pilot là sử dụng kết quả dự đoán từ YOLO26n Detect, đối chiếu với Ground Truth và thực hiện kiểm tra thủ công để phân loại các trường hợp. Những ảnh có dấu hiệu bỏ sót thật sẽ được ghi nhận nhằm phục vụ phân tích và xây dựng hướng thử nghiệm tiếp theo.

Pilot hiện được thực hiện trên phạm vi dữ liệu nhỏ nhằm kiểm tra quy trình và khả năng nhận diện lỗi. Kết quả của Pilot chưa được xem là kết luận tổng quát về hiệu năng của mô hình trên toàn bộ tập dữ liệu.

### 1.5. Tài liệu nghiên cứu tham khảo

Nhóm tham khảo tài liệu kỹ thuật của Ultralytics về Object Detection để tìm hiểu quy trình sử dụng mô hình phát hiện đối tượng, đầu ra Bounding Box, nhãn lớp và Confidence Score.

Tài liệu tham khảo:

- Ultralytics – Object Detection: https://docs.ultralytics.com/tasks/detect/

Tài liệu cung cấp kiến thức về quy trình phát hiện đối tượng và các thành phần trong kết quả dự đoán. Đây là cơ sở kỹ thuật hỗ trợ nhóm hiểu và đối chiếu kết quả Prediction với Ground Truth trong Pilot.

---

## 2. Dữ liệu và quyền sử dụng

### 2.1. Phạm vi dữ liệu Pilot

Pilot được thực hiện trên một tập thử nghiệm gồm 10 ảnh nhằm kiểm tra quy trình đối chiếu kết quả dự đoán của mô hình với Ground Truth và rà soát các trường hợp có dấu hiệu người nhỏ bị bỏ sót.

Phạm vi Pilot được giới hạn ở việc kiểm tra quy trình, phân loại lỗi và lựa chọn các trường hợp minh họa. Tập thử nghiệm này chưa đại diện cho toàn bộ dữ liệu và chưa được sử dụng để đưa ra kết luận tổng quát về hiệu năng của mô hình.

### 2.2. Đối tượng được rà soát

Đối tượng rà soát chính là người xuất hiện trong ảnh (Pedestrian). Quá trình đánh giá tập trung vào những trường hợp có kích thước nhỏ, những trường hợp có dấu hiệu bị mô hình bỏ sót và những trường hợp cần kiểm tra lại Ground Truth.

Trong quá trình rà soát, nhóm sử dụng các tiêu chí:

- Đối tượng có thuộc phạm vi Pedestrian cần đánh giá hay không.
- Đối tượng có Ground Truth phù hợp hay không.
- Đối tượng có kết quả Prediction tương ứng hay không.
- Trường hợp nào được xác định là bỏ sót thật.
- Trường hợp nào cần xem xét thêm do khung Bounding Box lệch, nhãn chưa hợp lệ hoặc chưa đủ căn cứ xác nhận.

### 2.3. Quy mô và phạm vi rà soát

Pilot ban đầu sử dụng 10 ảnh để kiểm tra kết quả dự đoán và thực hiện rà soát thủ công.

Quá trình kiểm tra được thực hiện trên các ảnh thử nghiệm, đối chiếu giữa Ground Truth và Prediction. Các trường hợp được ghi nhận theo từng đối tượng trong quá trình review, thay vì chỉ đánh giá tổng thể theo số lượng ảnh.

Việc phân loại và thống kê được thực hiện trong phạm vi Pilot, nhằm đánh giá sơ bộ quy trình rà soát và chuẩn bị cho các thử nghiệm tiếp theo.

### 2.4. Nguồn dữ liệu và quyền sử dụng

Dữ liệu được sử dụng trong Pilot cần được xác định nguồn gốc, nguồn cung cấp, thông tin về giấy phép và phạm vi được phép sử dụng.

Các thông tin về nguồn ảnh, quyền sử dụng, quyền chia sẻ và mục đích sử dụng cần được kiểm tra và ghi nhận trong Data Manifest của bài nộp.

Đối với những dữ liệu chưa xác minh được quyền sử dụng hoặc quyền chia sẻ, nhóm không mặc nhiên xem dữ liệu đó là dữ liệu được phép công khai. Việc chia sẻ dữ liệu cần tuân thủ điều kiện sử dụng của nguồn dữ liệu tương ứng.

### 2.5. Hạn chế về dữ liệu

Pilot được thực hiện trên quy mô nhỏ với 10 ảnh, do đó có những hạn chế:

- Số lượng ảnh thử nghiệm còn hạn chế.
- Kết quả rà soát có thể phụ thuộc vào cách diễn giải Ground Truth và tiêu chí phân loại.
- Chưa đánh giá trên một tập dữ liệu lớn, độc lập và có tính đại diện.
- Chưa đủ căn cứ để khẳng định tỷ lệ bỏ sót của mô hình trên toàn bộ tập dữ liệu.
- Các trường hợp chưa đủ căn cứ cần tiếp tục được xác minh trước khi sử dụng làm kết quả chính thức.

Do đó, kết quả Pilot được sử dụng để kiểm tra quy trình và xác định hướng cải thiện, không thay thế cho đánh giá mô hình trên tập dữ liệu đầy đủ.

---

## 3. Cài đặt và chạy lại

### 3.1. Mô hình sử dụng

Pilot sử dụng mô hình YOLO26n Detect để thực hiện dự đoán đối tượng trên các ảnh thử nghiệm.

Mô hình Detect trả về các thông tin liên quan đến đối tượng được phát hiện, bao gồm Bounding Box, nhãn lớp và Confidence Score. Các thông tin này được sử dụng để đối chiếu với Ground Truth và hỗ trợ quá trình review.

### 3.2. Cấu hình thử nghiệm

Các cấu hình được sử dụng trong Pilot:

| Thành phần | Giá trị |
|---|---|
| Model | YOLO26n Detect |
| Task | Object Detection |
| Input size | 640 |
| Confidence threshold | 0.25 |
| IoU threshold đối chiếu | 0.50 |
| Phạm vi thử nghiệm | 10 ảnh Pilot |
| Phương pháp xác minh | Review thủ công |

Các cấu hình trên được sử dụng trong phạm vi Pilot. Khi mở rộng thử nghiệm, nhóm cần giữ cấu hình nhất quán giữa các phương pháp đối chứng để bảo đảm khả năng so sánh.

### 3.3. Quy trình thực hiện

Quy trình Pilot được thực hiện theo các bước:

1. Chuẩn bị tập ảnh thử nghiệm và Ground Truth.
2. Chạy mô hình YOLO26n Detect trên tập ảnh.
3. Thu thập kết quả Prediction từ mô hình.
4. Đối chiếu Prediction với Ground Truth dựa trên Bounding Box và IoU.
5. Rà soát thủ công các trường hợp có dấu hiệu bỏ sót hoặc bất thường.
6. Phân loại kết quả review.
7. Tổng hợp số liệu và lựa chọn ảnh minh họa.
8. Ghi nhận hạn chế và đề xuất hướng thử nghiệm tiếp theo.

### 3.4. Tiêu chí đối chiếu

IoU (Intersection over Union) được sử dụng để đo mức độ chồng lấn giữa Bounding Box dự đoán và Bounding Box Ground Truth.

Trong Pilot, ngưỡng IoU 0.50 được sử dụng làm tiêu chí đối chiếu cho quá trình kiểm tra.

Việc đối chiếu không chỉ dựa trên IoU mà còn kết hợp kiểm tra nhãn, phạm vi đối tượng và kết quả review thủ công để tránh kết luận sai đối với những trường hợp khó xác định.

### 3.5. Khả năng tái thực hiện

Để có thể tái thực hiện Pilot, cần duy trì các thông tin:

- Tập ảnh sử dụng trong thử nghiệm.
- Ground Truth tương ứng.
- Phiên bản mô hình.
- Cấu hình chạy mô hình.
- Confidence threshold.
- IoU threshold.
- Kết quả Prediction.
- Bảng Review.
- Kết quả tổng hợp.

Các thông tin này cần được lưu trữ trong repository hoặc các thư mục evidence tương ứng nhằm phục vụ kiểm tra và tái thực hiện.

---

## 4. Đối chứng và kết quả

### 4.1. Kết quả rà soát Pilot

Pilot được thực hiện trên 10 ảnh thử nghiệm. Trong quá trình rà soát, nhóm ghi nhận 28 dòng review theo đối tượng và phân loại các trường hợp dựa trên kết quả đối chiếu Prediction với Ground Truth.

Kết quả rà soát sơ bộ:

| Nhóm kết quả | Số lượng |
|---|---:|
| Bỏ sót thật (True Miss) | 14 |
| Khớp (Matched) | 4 |
| Khung Bounding Box lệch (Box Mismatch) | 1 |
| Nhãn sai hoặc chưa đủ căn cứ | 9 |
| Tổng số dòng review | 28 |

Các số liệu trên phản ánh kết quả rà soát Pilot ban đầu. Những trường hợp chưa đủ căn cứ cần được kiểm tra lại trước khi sử dụng làm kết quả cuối cùng.

### 4.2. Phạm vi đối tượng đủ điều kiện rà soát

Trong 28 dòng review, kết quả phân loại sơ bộ theo tiêu chí Pedestrian Eligible được ghi nhận:

| Trạng thái | Số lượng |
|---|---:|
| Eligible – Có | 19 |
| Chưa rõ | 5 |
| Không | 4 |
| Tổng | 28 |

Trong 19 trường hợp được xác định là Eligible, kết quả phân loại sơ bộ gồm:

| Nhóm | Số lượng |
|---|---:|
| Bỏ sót thật | 14 |
| Khớp | 4 |
| Box Mismatch | 1 |
| Tổng | 19 |

### 4.3. Tỷ lệ ghi nhận trong Pilot

Trong phạm vi 19 trường hợp Eligible đã được rà soát sơ bộ, có 14 trường hợp được ghi nhận là bỏ sót thật.

Tỷ lệ bỏ sót ghi nhận trong Pilot được tính:

14 / 19 × 100 = 73.68%

Tỷ lệ 73.68% là tỷ lệ các trường hợp được ghi nhận là True Miss trong tập đối tượng Eligible của Pilot. Đây không phải Recall, False Negative Rate hoặc tỷ lệ bỏ sót của mô hình trên toàn bộ dataset.

Kết quả này chỉ phản ánh tập review Pilot đã thực hiện và cần được xác minh thêm về tiêu chí, tính độc lập của mẫu và độ tin cậy của Ground Truth.

### 4.4. Đối chứng với phương pháp chọn ngẫu nhiên

Theo định hướng bài toán, nhóm cần so sánh phương pháp lựa chọn ảnh có dấu hiệu lỗi phát hiện với phương pháp lựa chọn ngẫu nhiên (Random Baseline).

Hai phương pháp cần sử dụng cùng nguồn ảnh ứng viên và cùng số lượng ảnh K. Các ảnh sau khi lựa chọn cần được xác minh theo cùng một tiêu chí để tính tỷ lệ ảnh chứa lỗi mục tiêu.

Trong Pilot hiện tại, nhóm đã thực hiện rà soát 10 ảnh và ghi nhận các trường hợp có dấu hiệu bỏ sót. Tuy nhiên, chưa có kết quả đối chứng Random Baseline được xác minh đầy đủ trong báo cáo này.

Do đó, kết quả so sánh giữa Baseline và Proposed chưa được kết luận. Việc so sánh cần được thực hiện trong bước thử nghiệm tiếp theo.

### 4.5. Ý nghĩa của kết quả Pilot

Kết quả Pilot cho thấy nhóm đã thực hiện được quy trình chạy mô hình, đối chiếu Prediction với Ground Truth và phân loại các trường hợp review.

Việc ghi nhận những trường hợp bỏ sót thật giúp nhóm xác định các ảnh có dấu hiệu cần được kiểm tra thêm, đồng thời cung cấp cơ sở để xây dựng quy trình lựa chọn ảnh ứng viên trong thử nghiệm mở rộng.

Kết quả Pilot hiện mang tính khảo sát quy trình và phân tích ban đầu, chưa đủ căn cứ để kết luận phương pháp lựa chọn ảnh của nhóm tốt hơn phương pháp chọn ngẫu nhiên.

---

## 5. Phân tích lỗi và bước tiếp theo

### 5.1. Phân tích các loại lỗi

Trong quá trình review, nhóm ghi nhận các trường hợp có kết quả khác nhau giữa Prediction và Ground Truth.

Các nhóm trường hợp gồm:

- True Miss: đối tượng thuộc phạm vi đánh giá nhưng không có Prediction tương ứng.
- Matched: đối tượng có Prediction tương ứng đáp ứng tiêu chí đối chiếu.
- Box Mismatch: đối tượng có dấu hiệu được phát hiện nhưng Bounding Box chưa đáp ứng tiêu chí đối chiếu.
- Label Invalid hoặc Uncertain: trường hợp nhãn không hợp lệ, chưa đủ căn cứ hoặc cần xác minh thêm.

Việc phân loại các trường hợp trên giúp hạn chế việc xem mọi bất thường của Prediction đều là lỗi bỏ sót thật.

### 5.2. Hạn chế của Pilot

Pilot hiện có các hạn chế:

- Quy mô thử nghiệm nhỏ, chỉ gồm 10 ảnh.
- Số lượng review chưa đủ để đại diện cho toàn bộ dataset.
- Một số trường hợp cần xác minh thêm về phạm vi đối tượng và Ground Truth.
- Chưa thực hiện đối chứng Random Baseline hoàn chỉnh.
- Chưa đánh giá hiệu quả phương pháp trên một tập ảnh mở rộng độc lập.
- Tỷ lệ ghi nhận trong Pilot chưa thể đại diện cho hiệu năng chung của mô hình.

### 5.3. Hướng phát triển tiếp theo

Các bước tiếp theo được đề xuất:

1. Rà soát lại những trường hợp Label Invalid hoặc Uncertain.
2. Xác minh Ground Truth đối với các trường hợp chưa đủ căn cứ.
3. Hoàn thiện danh sách ảnh ứng viên có dấu hiệu True Miss.
4. Xây dựng phương pháp lựa chọn ảnh Proposed.
5. Thực hiện Random Baseline trên cùng nguồn ảnh và cùng số lượng K.
6. Review kết quả của hai phương pháp theo cùng tiêu chí.
7. Tổng hợp tỷ lệ ảnh chứa lỗi mục tiêu của mỗi phương pháp.
8. Mở rộng thử nghiệm trên tập ảnh lớn hơn.
9. Ghi nhận kết quả, hạn chế và khả năng tái thực hiện.

### 5.4. Kết luận phân tích

Pilot giúp nhóm kiểm tra bước đầu quy trình rà soát các trường hợp người nhỏ bị bỏ sót và xác định các vấn đề cần tiếp tục kiểm tra trong quá trình xây dựng phương pháp lựa chọn ảnh.

Các kết quả hiện tại được sử dụng làm cơ sở cho thử nghiệm tiếp theo. Nhóm chưa đưa ra kết luận về hiệu quả vượt trội của Proposed so với Random Baseline cho đến khi hoàn thành đối chứng và xác minh kết quả.

---

## 6. Demo và đóng góp

### 6.1. Mục tiêu Demo

Demo được thực hiện nhằm minh họa quy trình đối chiếu Prediction với Ground Truth và các trường hợp có dấu hiệu người nhỏ bị bỏ sót được ghi nhận trong Pilot.

Các ảnh minh họa được lựa chọn nhằm giúp người xem hiểu cách nhóm rà soát, phân loại và xác định các trường hợp cần kiểm tra thêm.

### 6.2. Các ảnh minh họa

#### Demo 1 – 000000032941

Ảnh minh họa được sử dụng để trình bày quá trình đối chiếu giữa Prediction và Ground Truth, đồng thời minh họa các trường hợp được ghi nhận trong review.


<img width="924" height="670" alt="000000032941_compare" src="https://github.com/user-attachments/assets/9e0fcffa-6eef-471b-9d25-5635832d0e8c" />

#### Demo 2 – 000000142472

Ảnh minh họa được sử dụng để trình bày các trường hợp True Miss được ghi nhận trong quá trình rà soát.


<img width="1288" height="510" alt="000000142472_compare" src="https://github.com/user-attachments/assets/80534f2a-39d0-45e2-aee3-6972d6a27bd7" />


#### Demo 3 – 000000369812

Ảnh minh họa được sử dụng để trình bày các trường hợp cần đối chiếu và kiểm tra giữa Prediction với Ground Truth.


<img width="1288" height="667" alt="000000369812_compare" src="https://github.com/user-attachments/assets/36f11bc5-fe12-453e-99c7-697de76c37ed" />


Các hình ảnh Demo cần được kiểm tra cùng với bảng review tương ứng nhằm bảo đảm nội dung trình bày phản ánh đúng kết quả thực tế.

### 6.3. Quy trình trình bày Demo

Quy trình trình bày:

1. Giới thiệu bài toán tìm thêm ảnh có người nhỏ bị bỏ sót.
2. Giới thiệu mô hình và cấu hình sử dụng trong Pilot.
3. Trình bày ảnh gốc và Ground Truth.
4. Trình bày kết quả Prediction.
5. Đối chiếu các trường hợp được ghi nhận trong Review.
6. Giải thích các trường hợp True Miss, Matched, Box Mismatch hoặc Uncertain.
7. Trình bày kết quả Pilot và những hạn chế.
8. Giới thiệu hướng phát triển tiếp theo.


### 6.5. Kết luận

Pilot là bước thử nghiệm ban đầu nhằm khảo sát quy trình tìm kiếm và rà soát các trường hợp người nhỏ bị mô hình phát hiện bỏ sót.

Thông qua việc chạy mô hình, đối chiếu Prediction với Ground Truth, thực hiện review và tổng hợp kết quả, nhóm đã ghi nhận các trường hợp cần kiểm tra và xây dựng hướng thử nghiệm tiếp theo.

Để đánh giá đầy đủ hiệu quả của phương pháp lựa chọn ảnh, nhóm cần hoàn thiện đối chứng Random Baseline, xác minh dữ liệu và mở rộng thử nghiệm trên tập ảnh lớn hơn.

Kết quả Pilot hiện được sử dụng làm cơ sở cho quá trình nghiên cứu và cải thiện quy trình lựa chọn dữ liệu, chưa phải kết luận cuối cùng về hiệu năng mô hình hoặc tính vượt trội của phương pháp.
