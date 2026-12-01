# Day 16 – Đề A: Tìm thêm ảnh có người nhỏ bị bỏ sót

> **Tệp minh chứng đi kèm:** [submission.json](submission.json) · [data_manifest.csv](data_manifest.csv) · [evidence/selected.csv](evidence/selected.csv) · [evidence/review_log.csv](evidence/review_log.csv) · [evidence/metrics.txt](evidence/metrics.txt) · [README.md](README.md)

---

## 1. Vấn đề và nghiên cứu

### 1.1. Bối cảnh và định nghĩa lỗi mục tiêu

Trong phát hiện đối tượng (Object Detection) cho cảnh đường phố, người đi bộ ở xa có kích thước hộp bao nhỏ thường dễ bị mô hình gọn nhẹ bỏ sót do độ phân giải đầu vào thấp, che khuất một phần hoặc nền phức tạp. Nhóm thực hiện **Đề A (Day 16)** nhằm xây dựng và đối chứng một cách chọn ảnh ưu tiên để tìm thêm ảnh chứa **người đi bộ nhỏ bị mô hình YOLO26n Detect bỏ sót**, so với đối chứng **chọn ngẫu nhiên (Random Baseline)** trên cùng kho ứng viên và cùng ngân sách kiểm tra `K = 10` ảnh/cách.

- **Đơn vị đánh giá (`evaluation_unit`):** cấp ảnh (`image`).
- **Định nghĩa lỗi mục tiêu (`target_failure`):** Ảnh chứa ít nhất một **người đi bộ hợp lệ** (đang đứng/đi trên đường, vỉa hè hoặc lối đi công cộng; loại trừ người ngồi trong cabin xe, hành khách sau kính tàu/xe buýt, hoặc người ngồi tại bàn) có bbox Ground Truth (GT) thuộc lớp `person` (không `iscrowd`) với chiều cao `0 < h_box ≤ 5%` chiều cao ảnh gốc, nhưng bị **YOLO26n Detect** (`Ultralytics 8.4.222`, `imgsz=640`, `conf=0.25`, đối chiếu 1–1 bằng thuật toán Hungarian ở ngưỡng `IoU ≥ 0.50`) **bỏ sót thật** sau khi xác minh trực quan.

### 1.2. Giả thuyết và lý do chọn phương pháp

- **Giả thuyết:** Trong kho ứng viên đã có nhãn COCO (`labeled pool`), những ảnh có nhiều bbox `person` nhỏ không ghép được 1–1 ở ngưỡng `IoU ≥ 0.50` với dự đoán của YOLO26n có xác suất chứa ít nhất một ca bỏ sót người đi bộ nhỏ thật cao hơn so với lấy mẫu ngẫu nhiên từ cùng kho.
- **Phương pháp đề xuất (`proposed`):** Chạy `YOLO26n Detect` trên toàn bộ kho 90 ảnh, ghép 1–1 tất cả bbox `person` (bao gồm cả hộp lớn để tránh khớp nhầm dự đoán của người lớn sang người nhỏ) bằng `scipy.optimize.linear_sum_assignment` với ngưỡng `IoU ≥ 0.50`, đếm số bbox người nhỏ chưa ghép (`auto_result = needs_review`) theo từng ảnh, rồi xếp hạng giảm dần (`suspected_misses` giảm dần, hòa thì theo `sample_id` tăng dần) để chọn top `K = 10` ảnh. Phương pháp hoàn toàn tất định (`seed = null`).
- **Đối chứng (`baseline`):** Chọn ngẫu nhiên không hoàn lại `K = 10` ảnh từ cùng kho 90 ảnh bằng `random.Random(16).sample(...)` (`seed = 16`).

### 1.3. Tài liệu kỹ thuật tham khảo

1. **Ultralytics – Object Detection Docs:** https://docs.ultralytics.com/tasks/detect/ — cung cấp đặc tả suy luận `detect`, định dạng hộp bao `xyxy`, nhãn lớp `person` (`cls=0`), ngưỡng tin cậy `conf` và cách xuất tệp dự đoán.
2. **Microsoft COCO Dataset (Lin et al., ECCV 2014):** https://cocodataset.org/#home — nguồn ảnh `COCO 2017 val`, quy ước nhãn `person` (bao gồm cả người trên phương tiện, đòi hỏi bước xác minh người đi bộ hợp lệ) và giấy phép Creative Commons gắn theo từng ảnh Flickr.

---

## 2. Dữ liệu và quyền sử dụng

### 2.1. Cách chia tập và quy mô

Tất cả 100 ảnh đều lấy từ **MS COCO 2017 validation** (`instances_val2017.json`), chọn cảnh đường phố/vỉa hè/giao thông có ít nhất một bbox `person` nhỏ (`≤ 5%` chiều cao ảnh gốc, không `iscrowd`) và được kê khai đầy đủ trong [data_manifest.csv](data_manifest.csv):

| Tập (`role`) | Số ảnh | Mục đích & quy tắc tách |
|---|---:|---|
| `dev` (Pilot cũ) | 9 | Xây dựng pipeline, kiểm tra ngưỡng và tạo minh họa Pilot (gồm 10 ảnh pilot ban đầu trừ 1 ảnh loại do lệch giấy phép). |
| `excluded` | 1 | `coco-000000098392` thuộc pilot cũ bị loại (`rights_status=review`) vì giấy phép hiện tại trên Flickr (`CC BY-NC-SA 2.0`) khác metadata COCO (`CC BY 2.0`). |
| `pool` (Kho đối chứng) | 90 | Kho ứng viên độc lập cho đối chứng `baseline` vs `proposed` (`728` bbox `person` không crowd, trong đó `258` bbox nhỏ). Không trùng ID, không trùng SHA-256 với tập `dev`, đã lọc gần trùng bằng `dHash`. |
| **Tổng cộng** | **100** | Mọi mẫu trong [evidence/selected.csv](evidence/selected.csv) đều thuộc `role=pool` và `rights_status=allowed`. |

### 2.2. Quyền sử dụng và quyền chia sẻ

- **Nhãn COCO:** thuộc COCO Consortium, giấy phép `CC BY 4.0`.
- **Ảnh gốc (90 ảnh pool):** phân bố giấy phép theo COCO gồm `CC BY-NC-SA 2.0` (41 ảnh), `CC BY-NC 2.0` (26 ảnh), `CC BY 2.0` (15 ảnh), `CC BY-SA 2.0` (8 ảnh). Phù hợp cho mục đích đánh giá học thuật phi thương mại (`noncommercial lab evaluation`).
- **Quyền chia sẻ minh họa:** Ảnh gốc toàn bộ kho không đưa lên repo công khai (`.gitignore` chặn `pilot_work/images/`, `pool_work/images/`, `pool_work/overlays/`). Nhóm chỉ giữ lại **7 ảnh minh họa overlay đã xác minh trang Flickr gốc (`source_page_check=photo_page`) và khớp giấy phép hiện hành**, ghi đầy đủ nguồn, tác giả, giấy phép và thay đổi (thêm khung GT/YOLO26n):
  - **4 ảnh minh họa từ kho đối chứng (`pool`):** đặt tại `A/evidence/examples/` (`3` ảnh `CC BY 2.0` và `1` ảnh `CC BY-NC 2.0` cho báo cáo lab phi thương mại).
  - **3 ảnh minh họa từ tập `dev` (Pilot):** đặt tại `A/DEMO/` (`1` ảnh `CC BY 2.0` và `2` ảnh `CC BY-SA 2.0`, giữ nguyên điều kiện ShareAlike).
- **Giới hạn dữ liệu:** Nhãn `person` của COCO gộp cả người ngồi trên xe/tàu và người ngồi quán cà phê; cảnh ảnh đa số là đô thị châu Âu/Mỹ/Nhật từ Flickr, không đại diện riêng cho giao thông Việt Nam; lọc `dHash` giảm gần trùng nhưng không thay cho mã cảnh (`scene_id`) xác thực (`group_id=unknown` trong `data_manifest.csv`).

---

## 3. Cài đặt và chạy lại

### 3.1. Môi trường và cấu hình cố định

| Thành phần | Giá trị thực chạy (từ `pool_work/run_config_pool.txt`) |
|---|---|
| Python / PyTorch / Ultralytics | `Python 3.13.15` · `torch 2.15.0+cpu` · `ultralytics 8.4.222` |
| Mô hình | `YOLO26n Detect` (`pilot_work/yolo26n.pt`), lớp `person` (`cls=0`) |
| Tham số suy luận & đối chiếu | `imgsz=640`, `conf=0.25`, `iou_match=0.50` (ghép 1–1 Hungarian trên toàn bộ GT `person`) |
| Thiết bị & trạng thái chạy | `cpu`, xử lý `90/90` ảnh, `run_error=0` (`728` GT tổng, `258` GT nhỏ, `19` tự khớp, `239` nghi sót) |
| Khóa danh sách đối chứng | `K=10` mỗi cách, `baseline seed=16`, `proposed` tất định (`seed=null`) → `17` ảnh duy nhất (`3` ảnh trùng giữa 2 danh sách) |

### 3.2. Lệnh chạy lại (PowerShell từ thư mục gốc repo)

```powershell
# 1) Suy luận YOLO26n trên 90 ảnh pool và ghép 1-1 GT/Prediction
$pool = "pool_work"
python pilot_work/run_trai_pipeline.py `
  --images-dir "$pool/images" `
  --gt-csv "$pool/people_gt.csv" `
  --run-predict --imgsz 640 --conf 0.25 --iou-thres 0.50 `
  --out-csv "$pool/candidates_pool.csv" `
  --overlay-dir "$pool/overlays" `
  --config-log "$pool/run_config_pool.txt"

# 2) Khóa hai danh sách K=10 (seed=16) và sinh bảng review ẩn phương pháp
python "$pool/submission_support/day16_score.py" lock `
  --manifest "$pool/submission_support/data_manifest.csv" `
  --gt "$pool/people_gt.csv" `
  --candidates "$pool/candidates_pool.csv" `
  --k 10 --seed 16 --out "$pool/review"

# 3) Sau khi hoàn tất xác minh 17 ảnh duy nhất (evidence/review_log.csv), xuất bảng chọn & chấm điểm
# (Lưu ý: day16_score.py yêu cầu cờ nhị phân true/false; báo cáo dưới đây trình bày song song cả
#  tỷ lệ bảo thủ trên K=10 và tỷ lệ loại 3 ca uncertain.)
```

---

## 4. Đối chứng và kết quả

### 4.1. Quy trình xác minh ẩn phương pháp (Blinded Verification)

Sau khi khóa hai danh sách trong `pool_work/review/locked_lists.csv`, 17 ảnh duy nhất (`10 + 10 - 3` ảnh trùng) cùng 17 overlay và **94 crop phóng đại** của các bbox `person` nhỏ được bàn giao độc lập (`quang_handoff_17_anh.zip`), **không kèm nhãn phương pháp (`baseline`/`proposed`) hay điểm xếp hạng (`ranking_trace.csv`)**. Quá trình rà soát 94 crop (có hỗ trợ AI rà ảnh, không đọc `locked_lists.csv` hay `ranking_trace.csv`) phân loại từng crop thành 5 nhóm và lưu nguyên văn tại [evidence/review_log.csv](evidence/review_log.csv):

- Tổng trên 17 ảnh duy nhất (**94 crop nhỏ**): **47** bỏ sót thật (`true miss`), **3** khớp (`matched`), **4** khung lệch (`box mismatch`), **19** ngoài phạm vi người đi bộ (người trên xe/tàu hoặc ngồi bàn), và **21** chưa đủ căn cứ (`uncertain`).
- Kết luận cấp ảnh trên 17 ảnh duy nhất: **10** ảnh có lỗi thật (`1`), **4** ảnh không có lỗi người đi bộ (`0`), và **3** ảnh `uncertain` (`coco-000000210273`, `coco-000000363188`, `coco-000000039484`).
- **Quy ước xử lý `uncertain`:** Trong [evidence/review_log.csv](evidence/review_log.csv), nhóm giữ nguyên trạng thái `uncertain` và **không đổi `uncertain` thành `0`**. Để tuân thủ định dạng cờ nhị phân `true`/`false` của [evidence/selected.csv](evidence/selected.csv) theo schema `day16-codex-v1`, 3 ảnh `uncertain` được ánh xạ bảo thủ sang `false` (nghĩa là *chưa xác minh được lỗi mục tiêu*) kèm ghi chú rõ trong cột `reference`, đồng thời báo cáo **song song cả hai cách tính tỷ lệ và biên độ nhạy**.

### 4.2. Bảng tổng hợp kết quả đối chứng (Đơn vị: ảnh)

| Cách tính | Baseline (`seed=16`) | Proposed (Top-K nghi sót) | Mức chênh (Proposed − Baseline) |
|---|---:|---:|---:|
| **1. Tỷ lệ bảo thủ theo K cố định (`K = 10`, cờ `verified=true` trong `selected.csv`)** | **4/10 (40.0%)** | **8/10 (80.0%)** | **+40.0 điểm phần trăm** |
| **2. Tỷ lệ trên tập xác minh được (loại `uncertain` khỏi mẫu số, theo `review_log.csv`)** | **4/8 (50.0%)** | **8/9 (88.9%)** | **+38.9 điểm phần trăm** |
| Biên bất lợi nhất cho Proposed (giả sử 2 `uncertain` Baseline = đúng, 1 `uncertain` Proposed = sai) | 6/10 (60.0%) | 8/10 (80.0%) | **+20.0 điểm phần trăm** |
| Biên thuận lợi nhất cho Proposed (giả sử 2 `uncertain` Baseline = sai, 1 `uncertain` Proposed = đúng) | 4/10 (40.0%) | 9/10 (90.0%) | **+50.0 điểm phần trăm** |

> **Kết luận đối chứng:** Dù tính theo mẫu số cố định `K = 10` (**80.0% vs 40.0%**, chênh **+40.0 điểm phần trăm**) hay loại 3 ca `uncertain` khỏi mẫu số (**88.9% vs 50.0%**, chênh **+38.9 điểm phần trăm**), phương pháp đề xuất đều vượt rõ rệt so với chọn ngẫu nhiên. Ngay cả ở biên độ nhạy bất lợi nhất cho Proposed, mức chênh vẫn đạt **+20.0 điểm phần trăm**.

### 4.3. Bảng chi tiết từng ảnh đã chọn

#### A. Danh sách Baseline (`method=baseline`, `K=10`, `seed=16`)

| Rank | `sample_id` | Nghi sót tự động | Tổng crop | Bỏ sót thật | Ngoài phạm vi | Chưa rõ | Kết luận `review_log` | Cờ `selected.csv` | Trùng Proposed? |
|---:|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `coco-000000306893` | 7 | 8 | 0 | 8 | 0 | `0` (người trên tàu điện) | `false` | Có (rank 5) |
| 2 | `coco-000000395801` | 4 | 4 | 1 | 0 | 1 | `1` (2 khung lệch, 1 bỏ sót thật) | `true` | Không |
| 3 | `coco-000000396338` | 0 | 1 | 0 | 1 | 0 | `0` (người trong cabin xe tải) | `false` | Không |
| 4 | `coco-000000266981` | 8 | 9 | 7 | 0 | 1 | `1` (1 khớp, 7 bỏ sót thật) | `true` | Có (rank 4) |
| 5 | `coco-000000338625` | 2 | 3 | 2 | 1 | 0 | `1` (1 trên xe buýt, 2 bỏ sót thật) | `true` | Không |
| 6 | `coco-000000210273` | 2 | 2 | 0 | 0 | 2 | `uncertain` | `false` *(bảo thủ)* | Không |
| 7 | `coco-000000363188` | 1 | 1 | 0 | 0 | 1 | `uncertain` | `false` *(bảo thủ)* | Không |
| 8 | `coco-000000006040` | 2 | 2 | 0 | 2 | 0 | `0` (hành khách sau kính tàu) | `false` | Không |
| 9 | `coco-000000336658` | 7 | 7 | 2 | 0 | 4 | `1` (1 khung lệch, 2 bỏ sót thật) | `true` | Có (rank 6) |
| 10 | `coco-000000553511` | 1 | 1 | 0 | 1 | 0 | `0` (lái xe trong cabin SUV) | `false` | Không |

#### B. Danh sách Proposed (`method=proposed`, `K=10`, xếp theo `suspected_misses` giảm dần)

| Rank | `sample_id` | Nghi sót tự động | Tổng crop | Bỏ sót thật | Ngoài phạm vi | Chưa rõ | Kết luận `review_log` | Cờ `selected.csv` | Trùng Baseline? |
|---:|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `coco-000000094751` | 11 | 11 | 9 | 0 | 2 | `1` (0 dự đoán person; 9 bỏ sót thật) | `true` | Không |
| 2 | `coco-000000135890` | 9 | 9 | 7 | 0 | 2 | `1` (7 bỏ sót thật trong cảnh thiếu sáng) | `true` | Không |
| 3 | `coco-000000243034` | 9 | 9 | 2 | 2 | 4 | `1` (1 khung lệch, 2 bỏ sót thật) | `true` | Không |
| 4 | `coco-000000266981` | 8 | 9 | 7 | 0 | 1 | `1` (1 khớp, 7 bỏ sót thật) | `true` | Có (rank 4) |
| 5 | `coco-000000306893` | 7 | 8 | 0 | 8 | 0 | `0` (toàn bộ 8 GT là hành khách tàu) | `false` | Có (rank 1) |
| 6 | `coco-000000336658` | 7 | 7 | 2 | 0 | 4 | `1` (1 khung lệch, 2 bỏ sót thật) | `true` | Có (rank 9) |
| 7 | `coco-000000463522` | 7 | 7 | 6 | 0 | 1 | `1` (6 bỏ sót thật ở vỉa hè xa) | `true` | Không |
| 8 | `coco-000000028993` | 6 | 8 | 5 | 0 | 1 | `1` (2 khớp, 5 bỏ sót thật) | `true` | Không |
| 9 | `coco-000000039484` | 6 | 6 | 0 | 4 | 2 | `uncertain` (4 ngồi bàn, 2 chưa rõ tư thế) | `false` *(bảo thủ)* | Không |
| 10 | `coco-000000105923` | 6 | 6 | 6 | 0 | 0 | `1` (0 dự đoán person; 6 bỏ sót thật) | `true` | Không |

### 4.4. Tách bạch kết quả Pilot (`dev`, 10 ảnh)

Trong giai đoạn phát triển quy trình (`dev`), nhóm đã chạy thử trên 10 ảnh pilot (`28` bbox nhỏ: `19` hợp lệ gồm `14` bỏ sót thật, `4` khớp, `1` khung lệch; `9` nhãn sai/chưa rõ; tỷ lệ theo đối tượng `14/19 = 73.68%`, `8/10` ảnh có bỏ sót thật — chi tiết tại [DEMO/pilot_summary.md](DEMO/pilot_summary.md)). **Các con số Pilot này chỉ phục vụ kiểm tra quy trình trên tập `dev`, hoàn toàn tách biệt và không dùng làm kết quả đối chứng trên kho 90 ảnh.**

---

## 5. Phân tích lỗi, giới hạn và bước tiếp theo

### 5.1. Ca sai điển hình của phương pháp Proposed (`coco-000000306893`, Rank 5)

- **Hiện tượng:** `coco-000000306893` đứng **hạng 5** trong danh sách Proposed với `7` nghi sót tự động (`8` bbox `person` nhỏ trong GT, `1` khớp ở `conf=0.30`). Tuy nhiên, sau khi rà tất cả 8 crop, **cả 8/8 đối tượng đều là hành khách ngồi sau cửa kính tàu điện**, không thuộc phạm vi người đi bộ trên đường (`verified=false`).
- **Nguyên nhân gốc:** Nhãn `person` của COCO không phân biệt *người đi bộ ngoài đường* với *hành khách/lái xe trong phương tiện*. Tương tự, ở danh sách Baseline, 3 ảnh `false` còn lại (`coco-000000396338`, `coco-000000006040`, `coco-000000553511`) cũng đều rơi vào tình huống người trong cabin xe tải, tàu điện hoặc SUV.
- **Hướng khắc phục:** Trước khi xếp hạng, có thể lọc giảm trọng số những bbox `person` nhỏ nằm hoàn toàn bên trong bbox phương tiện (`bus`, `train`, `car`, `truck`) với tỷ lệ giao `IoA ≥ 0.80` để loại bớt hành khách sau kính xe khỏi top ứng viên.

### 5.2. Ca chưa đủ căn cứ (`uncertain`) và khung lệch (`box mismatch`)

- **Ca `uncertain` (`3/17` ảnh):** `coco-000000210273` (2 crop chồng lấn xe đạp/xe buýt, model đã có khung `0.29` và `0.26` phủ rộng sang người kế bên), `coco-000000363188` (1 crop chỉ thấy đỉnh đầu sau đám đông), và `coco-000000039484` (4 người ngồi bàn ngoài quán cà phê + 2 người bị SUV/bàn ghế che, không rõ đứng hay ngồi). Việc tách riêng `uncertain` tránh làm méo kết quả theo bất kỳ chiều nào.
- **Khung lệch (`4` crop trên `3` ảnh):** Ở `coco-000000395801` (`person_id=1695114, 1746489`), `coco-000000336658` (`2011384`) và `coco-000000243034` (`1699976`), GT chỉ khoanh phần đầu hoặc phần thân bị che, trong khi YOLO26n bao toàn thân (`IoU < 0.50`). Bộ ghép tự động gắn cờ `needs_review`, nhưng bước xác minh loại đúng các ca này khỏi lỗi bỏ sót thật.

### 5.3. Giới hạn của thử nghiệm hiện tại

1. **Giả thiết kho đã có nhãn (`labeled pool`):** Phương pháp xếp hạng hiện tại sử dụng bbox GT COCO của kho 90 ảnh để đếm nghi sót. Nếu áp dụng cho kho ảnh **chưa gán nhãn** ngoài thực tế, cần thay tín hiệu xếp hạng bằng phương pháp không cần GT (ví dụ: chênh lệch giữa suy luận toàn ảnh `imgsz=640` và suy luận cắt ô phóng đại SAHI/tiling hoặc mô hình giáo viên lớn hơn như YOLO26l/x).
2. **Cỡ mẫu `K = 10` còn nhỏ** (17 ảnh duy nhất), do đó khoảng tin cậy thống kê của tỷ lệ còn rộng; nên mở rộng lên `K = 25–30` nếu có thêm nhân lực rà ảnh.
3. **Phương pháp xác minh 17 ảnh:** Nhật ký rà 94 crop được thực hiện bằng AI hỗ trợ rà ảnh ở chế độ ẩn xếp hạng (`blinded`). Ở bước hoàn thiện sản xuất, nên có thêm vòng kiểm tra chéo độc lập của người gán nhãn thứ hai trên toàn bộ 17 ảnh (đặc biệt là 3 ảnh `uncertain`) để tính độ đồng thuận (Cohen's kappa).

---

## 6. Minh họa được phép chia sẻ và đóng góp

### 6.1. Ảnh minh họa từ kho đối chứng (`pool` — `A/evidence/examples/`)

Tất cả 4 ảnh dưới đây đều đã xác minh trực tiếp trang Flickr gốc (`source_page_check=photo_page`) với giấy phép khớp metadata COCO. Nhóm đã tạo ảnh so sánh ghép đôi (trái: GT COCO — đỏ = nghi sót, xanh = khớp, xám = người lớn; phải: dự đoán YOLO26n màu xanh dương kèm `conf`).

#### Minh họa 1 – `coco-000000094751` (Proposed Rank #1 · `verified=true` · 9 bỏ sót thật / 11 GT nhỏ)

![Minh họa 1 – 000000094751](evidence/examples/000000094751_compare.jpg)

- **Phân tích:** YOLO26n không phát hiện bất kỳ người nào (`0 person`) dù có 11 bbox người nhỏ dọc lối đi bộ ven biển phía sau lan can; xác minh ghi nhận **9 ca bỏ sót thật** rõ đầu/thân (`1188572, 1725163, 1732800, 433375, 468539, 518094, 524395, 554861, 565284`) và 2 ca chưa rõ do cột biển che (`2026687, 2032597`).
- **Nguồn & giấy phép:** *"This way. No! That way. Wrong! Go this. . . . . ."* bởi **elsie** ([Flickr](https://www.flickr.com/photos/elsie/9572416/)), giấy phép [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). *Thay đổi:* ghép đôi trái/phải và vẽ khung GT/YOLO26n phục vụ minh họa Day 16.

#### Minh họa 2 – `coco-000000028993` (Proposed Rank #8 · `verified=true` · 5 bỏ sót thật, 2 khớp, 1 chưa rõ)

![Minh họa 2 – 000000028993](evidence/examples/000000028993_compare.jpg)

- **Phân tích:** Trong cụm người đi bộ ở xa sau dãy trụ cứu hỏa vàng, YOLO26n khớp được **2 người** (`1721399` với `conf=0.56`, `1732681` với `conf=0.27`, khung xanh lá) nhưng bỏ sót **5 người đi bộ nhỏ** kế bên (`1686840, 1742075, 1753064, 1759561, 1760015`, khung đỏ); 1 người chồng lấn để `uncertain` (`1739537`).
- **Nguồn & giấy phép:** *"Only built for gold hydrants."* bởi **55667141@N08** ([Flickr](https://www.flickr.com/photos/55667141@N08/5355925412/)), giấy phép [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). *Thay đổi:* ghép đôi trái/phải và vẽ khung GT/YOLO26n phục vụ minh họa Day 16.

#### Minh họa 3 – `coco-000000210273` (Baseline Rank #6 · `review=uncertain` · ánh xạ bảo thủ `false`)

![Minh họa 3 – 000000210273](evidence/examples/000000210273_compare.jpg)

- **Phân tích:** Minh họa một ca mơ hồ điển hình: cả 2 bbox nhỏ (`1678049` sát nhóm xe đạp gần dải phân cách, `2205257` bị xe buýt xanh che phần dưới) đều nằm trong vùng YOLO26n đã dự đoán khung rộng hơn (`p 0.29` và `p 0.26`), không đủ căn cứ tách chắc một người đi bộ độc lập bị bỏ sót. Vì vậy ca này được giữ `uncertain` trong nhật ký rà ảnh, tách khỏi mẫu số khi tính tỷ lệ xác minh được (`4/8` vs `8/9`).
- **Nguồn & giấy phép:** *"Wuhan | Bussirong"* bởi **toehk** ([Flickr](https://www.flickr.com/photos/toehk/5336041838/)), giấy phép [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). *Thay đổi:* ghép đôi trái/phải và vẽ khung GT/YOLO26n phục vụ minh họa Day 16.

#### Minh họa 4 – `coco-000000396338` (Baseline Rank #3 · `verified=false` · ngoài phạm vi người đi bộ)

![Minh họa 4 – 000000396338](evidence/examples/000000396338_compare.jpg)

- **Phân tích:** Minh họa ca âm tính (`verified=false`): bbox nhỏ duy nhất (`1252167`) là người ngồi trong cabin xe tải trắng (ngoài phạm vi người đi bộ) và thực tế mô hình cũng đã phát hiện khung này (`p 0.44`).
- **Nguồn & giấy phép:** *"0521-R1"* bởi **drgregorybuford** ([Flickr](https://www.flickr.com/photos/drgregorybuford/8027479332/)), giấy phép [CC BY-NC 2.0](https://creativecommons.org/licenses/by-nc/2.0/) (dùng cho báo cáo học thuật phi thương mại). *Thay đổi:* ghép đôi trái/phải và vẽ khung GT/YOLO26n phục vụ minh họa Day 16.

### 6.2. Ảnh minh họa bổ sung từ tập Pilot (`dev` — `A/DEMO/`)

Nhóm vẫn giữ 3 ảnh minh họa Pilot sẵn có (chi tiết tại [DEMO/demo_01_000000032941.md](DEMO/demo_01_000000032941.md), [DEMO/demo_02_000000142472.md](DEMO/demo_02_000000142472.md), [DEMO/demo_03_000000369812.md](DEMO/demo_03_000000369812.md)):

- `DEMO/000000032941_compare.jpg` — *"Damaged Traffic Light - Junction of High Road & White Hart Lane"*, Flickr **alanstanton** ([link](https://www.flickr.com/photos/alanstanton/8224728949/)), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) *(overlay GT/YOLO26n, giữ nguyên điều kiện chia sẻ tương tự BY-SA 2.0)*.
- `DEMO/000000142472_compare.jpg` — *"Golders Green Road, Golders Green - shops"*, Flickr **ell-r-brown** ([link](https://www.flickr.com/photos/ell-r-brown/7871818696/)), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) *(overlay GT/YOLO26n)*.
- `DEMO/000000369812_compare.jpg` — *"Newlon - Somebody waived the rules?"*, Flickr **alanstanton** ([link](https://www.flickr.com/photos/alanstanton/7098368435/)), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) *(overlay GT/YOLO26n, giữ nguyên điều kiện chia sẻ tương tự BY-SA 2.0)*.

### 6.3. Đóng góp của nhóm

| Thành viên / Vai trò | Phần việc thực hiện |
|---|---|
| **Dũng** | Điều phối đề A, tách tập `dev` (Pilot) vs `pool` (90 ảnh COCO), tổng hợp quyền dữ liệu và rà soát bài nộp cuối. |
| **Đá** | Tuyển lọc 90 ảnh pool từ COCO 2017 val, kiểm tra trùng ID/SHA-256/dHash, đối chiếu nguồn Flickr/giấy phép (`sources.csv`, `data_manifest.csv`) và chuẩn bị `day16_score.py`. |
| **Trại** | Xây dựng và chạy `pilot_work/run_trai_pipeline.py` (YOLO26n Detect + ghép 1–1 Hungarian + sinh overlay và 94 crop), khóa danh sách đối chứng `K=10, seed=16`. |
| **Quang** | Thực hiện rà soát 17 ảnh duy nhất (94 crop) ở chế độ ẩn phương pháp/xếp hạng (có hỗ trợ AI rà ảnh), lập nhật ký `review_log.csv` phân rõ bỏ sót thật, khung lệch, ngoài phạm vi và `uncertain`. |
| **Hùng** | Tổng hợp kết quả đối chứng, xuất `A/evidence/selected.csv`, hoàn thiện `A/submission.json`, `A/report.md`, `A/README.md` và lựa chọn ảnh minh họa được phép chia sẻ. |
