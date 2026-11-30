ĐỀ A | COCO 2017 VAL | LÔ THỬ
Có 10 ảnh đường phố chọn bằng kiểm tra bố cục và nhãn COCO trước khi chạy mô hình.
Có 89 nhãn person không thuộc iscrowd, trong đó 28 khung cao không quá 5% chiều cao ảnh gốc. COCO ghi person, không tách người đi bộ theo ngữ cảnh; Quang cần kiểm tra người đi bộ thật trước khi tính kết quả.
Không phải mẫu ngẫu nhiên đại diện cho cả COCO. Không có dự đoán hoặc số ca model bỏ sót trong gói này.
Ảnh JPEG nguyên bản nằm trong images/. people_gt.csv có một dòng cho mỗi person không thuộc iscrowd. person_id là ID nhãn COCO. x1,y1,x2,y2 ở hệ tọa độ pixel của ảnh gốc. is_small=1 đánh dấu khung cao không quá 5% chiều cao ảnh. Dùng cả khung lớn khi ghép dự đoán, chỉ báo cáo khung nhỏ hợp lệ.
Trại có thể mở terminal tại thư mục giải nén rồi chạy: yolo detect predict model=yolo26n.pt source=images imgsz=640 conf=0.25 save=True save_txt=True save_conf=True project=runs name=pilot
Nguồn: COCO 2017 validation, https://cocodataset.org/#download. Ảnh tải từ máy chủ ảnh COCO; nhãn instances_val2017.json lấy từ bản sao https://huggingface.co/datasets/merve/coco/blob/main/annotations/instances_val2017.json.
sources.csv lưu liên kết ảnh Flickr gốc và giấy phép từng ảnh theo COCO. Tên tác giả/tài khoản chỉ ghi khi lấy được; trước khi đăng lại công khai hoặc đưa ảnh vào slide phổ biến, đối chiếu trang gốc để ghi công và tuân thủ giấy phép từng ảnh. Nhãn gốc: COCO Consortium, CC BY 4.0; bảng CSV được lọc và đổi định dạng tọa độ.
