# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

> **Báo cáo chi tiết đầy đủ:** xem [report.md](report.md) · **Cấu hình nộp bài:** [submission.json](submission.json) · **Manifest dữ liệu:** [data_manifest.csv](data_manifest.csv) · **Bảng chọn đối chứng:** [evidence/selected.csv](evidence/selected.csv) · **Nhật ký rà 17 ảnh (94 crop):** [evidence/review_log.csv](evidence/review_log.csv) · **Tóm tắt chỉ số:** [evidence/metrics.txt](evidence/metrics.txt).

### Vấn đề và nghiên cứu

- **Phạm vi & lỗi mục tiêu:** Tìm thêm ảnh đường phố có ít nhất một **người đi bộ hợp lệ** (đang đứng/đi, không ngồi trên xe hay tại bàn) có bbox GT `person` (không `iscrowd`) cao `> 0` và `≤ 5%` chiều cao ảnh gốc mà mô hình **YOLO26n Detect** (`Ultralytics 8.4.222`, `imgsz=640`, `conf=0.25`, ghép 1–1 Hungarian `IoU ≥ 0.50`) bỏ sót thật sau khi xác minh trực quan.
- **Giả thuyết & phương pháp:** Trên kho ứng viên đã có nhãn COCO (`labeled pool` 90 ảnh), xếp hạng giảm dần theo số bbox `person` nhỏ không ghép được 1–1 với dự đoán của YOLO26n (hòa thì theo `sample_id`) sẽ thu được tỷ lệ ảnh chứa lỗi bỏ sót thật cao hơn so với chọn ngẫu nhiên cùng `K = 10`.
- **Tài liệu kỹ thuật tham khảo:** [Ultralytics – Object Detection](https://docs.ultralytics.com/tasks/detect/) và [MS COCO Dataset](https://cocodataset.org/#home) (quy ước nhãn `person` và giấy phép ảnh Flickr). Chi tiết tại mục 1 trong [report.md](report.md#1-vấn-đề-và-nghiên-cứu).

### Dữ liệu và quyền sử dụng

- **Nguồn & cách chia tập ([data_manifest.csv](data_manifest.csv)):** 100 ảnh trích từ **COCO 2017 val** (`instances_val2017.json`), tách thành:
  - `dev` = **9 ảnh** pilot hợp lệ (phát triển quy trình, không trộn vào kết quả pool);
  - `excluded` = **1 ảnh** pilot (`coco-000000098392`) do giấy phép hiện tại trên Flickr lệch với metadata COCO;
  - `pool` = **90 ảnh** mới độc lập (`728` bbox `person` không crowd, `258` bbox nhỏ), không trùng ID/SHA-256 với `dev`, đã lọc gần trùng bằng `dHash`. Mọi mẫu trong `evidence/selected.csv` đều thuộc `pool` với `rights_status=allowed`.
- **Quyền sử dụng & chia sẻ:** Nhãn COCO thuộc `CC BY 4.0`; 90 ảnh pool đều có giấy phép Creative Commons cho phép đánh giá lab phi thương mại (`41` BY-NC-SA 2.0, `26` BY-NC 2.0, `15` BY 2.0, `8` BY-SA 2.0). Kho ảnh gốc không đưa lên repo công khai; chỉ chia sẻ **4 ảnh minh họa từ pool** (`evidence/examples/`, gồm 3 ảnh `CC BY 2.0` và 1 ảnh `CC BY-NC 2.0`) cùng **3 ảnh minh họa từ dev** (`DEMO/`, `1` `CC BY 2.0` và `2` `CC BY-SA 2.0`) đã kiểm khớp trang Flickr gốc và ghi đầy đủ nguồn/tác giả/thay đổi trong [report.md](report.md#6-minh-họa-được-phép-chia-sẻ-và-đóng-góp).
- **Giới hạn:** Nhãn `person` COCO bao gồm người trên xe/ngồi quán; ảnh Flickr thiên về đô thị nước ngoài, không đại diện riêng cho đường Việt Nam.

### Cài đặt và chạy lại

- **Môi trường:** `Python 3.13.15`, `ultralytics 8.4.222`, `torch 2.15.0+cpu`, `scipy`, `Pillow`; mô hình `pilot_work/yolo26n.pt` (`imgsz=640`, `conf=0.25`, `iou_match=0.50`, `run_error=0` trên 90/90 ảnh — log tại `pool_work/run_config_pool.txt`).
- **Lệnh tái lập (PowerShell tại thư mục gốc repo):**
  ```powershell
  python pilot_work/run_trai_pipeline.py --images-dir pool_work/images --gt-csv pool_work/people_gt.csv --run-predict --imgsz 640 --conf 0.25 --iou-thres 0.50 --out-csv pool_work/candidates_pool.csv --overlay-dir pool_work/overlays --config-log pool_work/run_config_pool.txt
  python pool_work/submission_support/day16_score.py lock --manifest pool_work/submission_support/data_manifest.csv --gt pool_work/people_gt.csv --candidates pool_work/candidates_pool.csv --k 10 --seed 16 --out pool_work/review
  ```

### Đối chứng và kết quả

- **Điều kiện so sánh:** Cùng kho 90 ảnh (`coco-val2017-day16-labeled-pool90`), cùng `K = 10` ảnh/cách, đơn vị đếm là **ảnh**. `baseline` chọn ngẫu nhiên với `seed = 16`; `proposed` xếp hạng tất định (`seed = null`) theo số bbox người nhỏ chưa khớp. Hai danh sách được khóa trước khi rà **17 ảnh duy nhất** (`94` crop; có `3` ảnh trùng giữa hai danh sách: `coco-000000266981`, `coco-000000306893`, `coco-000000336658`) theo chế độ ẩn phương pháp/xếp hạng (AI hỗ trợ rà ảnh, không đọc `locked_lists.csv` hay `ranking_trace.csv`).
- **Xử lý 3 ảnh `uncertain` (`coco-000000210273`, `coco-000000363188`, `coco-000000039484`):** Giữ nguyên nhãn `uncertain` (không đổi thành `0`) trong [evidence/review_log.csv](evidence/review_log.csv); khi xuất [evidence/selected.csv](evidence/selected.csv) theo cờ nhị phân `true`/`false`, ánh xạ bảo thủ thành `false` (*chưa xác minh được lỗi mục tiêu*) kèm ghi chú trong `reference`, và báo cáo song song cả hai cách tính:

| Cách tính (Đơn vị: ảnh) | Baseline (`seed=16`) | Proposed (Top-K nghi sót) | Mức chênh (Proposed − Baseline) |
|---|---:|---:|---:|
| **Theo K cố định (`K = 10`, `verified=true` trong `evidence/selected.csv`)** | **4/10 (40.0%)** | **8/10 (80.0%)** | **+40.0 điểm phần trăm** |
| **Loại `uncertain` khỏi mẫu số (theo quy ước `evidence/review_log.csv`)** | **4/8 (50.0%)** | **8/9 (88.9%)** | **+38.9 điểm phần trăm** |
| Biên độ nhạy cho 3 ca `uncertain` (bất lợi nhất → thuận lợi nhất cho Proposed) | 6/10 → 4/10 | 8/10 → 9/10 | **+20.0 → +50.0 điểm phần trăm** |

- **Bằng chứng:** [evidence/selected.csv](evidence/selected.csv) (20 dòng: 10 baseline + 10 proposed), [evidence/review_log.csv](evidence/review_log.csv) (17 ảnh / 94 crop), [evidence/metrics.txt](evidence/metrics.txt), và bảng chi tiết từng ảnh trong [report.md](report.md#43-bảng-chi-tiết-từng-ảnh-đã-chọn).

### Phân tích lỗi và bước tiếp theo

- **Ca sai của Proposed (`coco-000000306893`, Rank 5):** Có 7 nghi sót tự động (8 bbox `person` nhỏ) nhưng cả 8/8 đều là hành khách sau kính tàu điện (`verified=false`). Nguyên nhân là lớp `person` của COCO gộp cả người trên phương tiện; tương tự ở Baseline (`coco-000000396338`, `coco-000000006040`, `coco-000000553511`).
- **Ca `uncertain` và khung lệch:** 3 ảnh `uncertain` do che khuất/chồng lấn sát khung rộng hơn của YOLO (`coco-000000210273`, `coco-000000363188`, `coco-000000039484`); 4 crop bị gắn cờ nghi sót thực chất là khung lệch GT đầu/thân (`coco-000000395801`, `coco-000000336658`, `coco-000000243034`).
- **Giới hạn & bước tiếp theo:** (1) Phương pháp hiện dùng GT của `labeled pool`; để chạy trên kho **chưa gán nhãn**, cần thay bộ xếp hạng bằng tín hiệu không cần GT (như so sánh `imgsz=640` với SAHI/tiling hoặc mô hình lớn hơn); (2) lọc trừ bbox `person` nhỏ nằm gọn trong bbox phương tiện (`IoA ≥ 0.80`) để giảm ca hành khách; (3) tăng `K` và bổ sung người rà độc lập thứ hai kiểm chéo 17 ảnh (nhất là 3 ca `uncertain`).

### Demo và đóng góp

- **Ảnh minh họa được phép chia sẻ (4 ảnh pool trong `evidence/examples/` + 3 ảnh dev trong `DEMO/`):**
  1. [000000094751_compare.jpg](evidence/examples/000000094751_compare.jpg) — Proposed Rank #1 (`verified=true`, 9 bỏ sót thật, 0 dự đoán person) — Flickr **elsie**, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
  2. [000000028993_compare.jpg](evidence/examples/000000028993_compare.jpg) — Proposed Rank #8 (`verified=true`, 5 bỏ sót thật + 2 khớp + 1 chưa rõ) — Flickr **55667141@N08**, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
  3. [000000210273_compare.jpg](evidence/examples/000000210273_compare.jpg) — Baseline Rank #6 (`review=uncertain`, ánh xạ bảo thủ `false`) — Flickr **toehk**, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
  4. [000000396338_compare.jpg](evidence/examples/000000396338_compare.jpg) — Baseline Rank #3 (`verified=false`, người trong cabin xe tải) — Flickr **drgregorybuford**, [CC BY-NC 2.0](https://creativecommons.org/licenses/by-nc/2.0/).
  - Kèm 3 ảnh Pilot `dev` đã có trong `DEMO/` (`000000032941_compare.jpg`, `000000142472_compare.jpg`, `000000369812_compare.jpg`) có ghi công đầy đủ trong [report.md](report.md#62-ảnh-minh-họa-bổ-sung-từ-tập-pilot-dev--ademo).
- **Đóng góp thành viên:** Dũng (điều phối đề A, chia tập, rà bài nộp) · Đá (lọc 90 ảnh pool, kiểm quyền Flickr/COCO, manifest & `day16_score.py`) · Trại (pipeline YOLO26n + ghép 1–1 Hungarian + khóa danh sách) · Quang (rà 17 ảnh/94 crop ẩn phương pháp có hỗ trợ AI) · Hùng (tính đối chứng, xuất `selected.csv`, hoàn thiện `submission.json`, báo cáo và ảnh minh họa). Chi tiết xem [report.md](report.md#63-đóng-góp-của-nhóm).
