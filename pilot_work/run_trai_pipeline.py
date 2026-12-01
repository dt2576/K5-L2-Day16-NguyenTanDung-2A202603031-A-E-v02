import argparse
import csv
import platform
from pathlib import Path

import numpy as np
import torch
import ultralytics
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import linear_sum_assignment
from ultralytics import YOLO

DEFAULT_MODEL = "yolo26n.pt"
DEFAULT_IMGSZ = 640
DEFAULT_CONF = 0.25
DEFAULT_IOU_MATCH = 0.50


def load_font(size: int = 14):
    """Load a readable font across Windows/Linux, falling back cleanly."""
    for candidate in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def compute_iou(box_a, box_b) -> float:
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def match_one_to_one(gt_boxes, pred_boxes, iou_thres: float = 0.50):
    """1-to-1 bipartite matching restricted to pairs with IoU >= iou_thres."""
    m, n = len(gt_boxes), len(pred_boxes)
    iou_mat = np.zeros((m, n), dtype=float)
    for i, gb in enumerate(gt_boxes):
        for j, pb in enumerate(pred_boxes):
            iou_mat[i, j] = compute_iou(gb, pb)

    matched = {}
    if m > 0 and n > 0:
        valid_scores = np.where(iou_mat >= iou_thres, iou_mat, 0.0)
        row_ind, col_ind = linear_sum_assignment(-valid_scores)
        for r, c in zip(row_ind, col_ind):
            if iou_mat[r, c] >= iou_thres:
                matched[r] = (c, float(iou_mat[r, c]))
    return matched, iou_mat


def draw_label(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, bg_color, font, text_color=(255, 255, 255)):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 2
    tx = max(0, int(x))
    ty = max(0, int(y) - th - pad * 2)
    draw.rectangle([tx, ty, tx + tw + pad * 2, ty + th + pad * 2], fill=bg_color)
    draw.text((tx + pad, ty + pad - bbox[1]), text, fill=text_color, font=font)


def draw_side_by_side(
    img_path: Path,
    gt_rows,
    pred_boxes,
    pred_confs,
    matched,
    out_path: Path,
    conf_thres: float,
    imgsz: int,
    font,
):
    """Render side-by-side image: left = GT boxes (small highlighted), right = YOLO person predictions."""
    orig = Image.open(img_path).convert("RGB")
    w, h = orig.size
    header_h = 30

    left = orig.copy()
    dl = ImageDraw.Draw(left)
    for i, r in enumerate(gt_rows):
        box = [float(r["x1"]), float(r["y1"]), float(r["x2"]), float(r["y2"])]
        is_small = str(r["is_small"]) == "1"
        if is_small:
            if i in matched:
                color = (0, 200, 90)
                tag = f"{r['person_id']}"
            else:
                color = (235, 50, 50)
                tag = f"{r['person_id']}"
            dl.rectangle(box, outline=color, width=2)
            draw_label(dl, box[0], box[1], tag, color, font)
        else:
            dl.rectangle(box, outline=(170, 170, 170), width=1)

    right = orig.copy()
    dr = ImageDraw.Draw(right)
    for pb, conf in zip(pred_boxes, pred_confs):
        color = (0, 150, 255)
        dr.rectangle(pb, outline=color, width=2)
        draw_label(dr, pb[0], pb[1], f"p {conf:.2f}", color, font)

    canvas = Image.new("RGB", (w * 2 + 8, h + header_h), (24, 28, 32))
    canvas.paste(left, (0, header_h))
    canvas.paste(right, (w + 8, header_h))
    dc = ImageDraw.Draw(canvas)
    dc.text((8, 6), f"GT: {img_path.name} (Do=nghi sot, Xanh=khop, Xam=lon)", fill=(255, 255, 255), font=font)
    dc.text(
        (w + 16, 6),
        f"YOLO26n (conf>={conf_thres}, imgsz={imgsz}): {len(pred_boxes)} person",
        fill=(120, 220, 255),
        font=font,
    )
    canvas.save(out_path, quality=95)


def draw_small_crop(
    img_path: Path,
    gt_row,
    gt_box,
    is_matched: bool,
    pred_boxes,
    pred_confs,
    out_path: Path,
    font,
):
    """Render zoomed 4x side-by-side crop around a small GT person for Quang's visual check."""
    orig = Image.open(img_path).convert("RGB")
    w, h = orig.size
    x1, y1, x2, y2 = gt_box
    bw, bh = max(1.0, x2 - x1), max(1.0, y2 - y1)
    pad = max(36.0, max(bw, bh) * 2.5)
    cx1 = max(0, int(np.floor(x1 - pad)))
    cy1 = max(0, int(np.floor(y1 - pad)))
    cx2 = min(w, int(np.ceil(x2 + pad)))
    cy2 = min(h, int(np.ceil(y2 + pad)))

    crop_w, crop_h = max(1, cx2 - cx1), max(1, cy2 - cy1)
    scale = max(2, min(5, max(1, 360 // max(crop_w, crop_h))))

    left_crop = orig.crop((cx1, cy1, cx2, cy2)).resize((crop_w * scale, crop_h * scale), Image.Resampling.NEAREST)
    dl = ImageDraw.Draw(left_crop)
    gt_color = (0, 200, 90) if is_matched else (235, 50, 50)
    gt_scaled = [(x1 - cx1) * scale, (y1 - cy1) * scale, (x2 - cx1) * scale, (y2 - cy1) * scale]
    dl.rectangle(gt_scaled, outline=gt_color, width=3)

    right_crop = orig.crop((cx1, cy1, cx2, cy2)).resize((crop_w * scale, crop_h * scale), Image.Resampling.NEAREST)
    dr = ImageDraw.Draw(right_crop)
    for pb, conf in zip(pred_boxes, pred_confs):
        if pb[2] < cx1 or pb[0] > cx2 or pb[3] < cy1 or pb[1] > cy2:
            continue
        pb_scaled = [
            max(0, (pb[0] - cx1) * scale),
            max(0, (pb[1] - cy1) * scale),
            min(crop_w * scale - 1, (pb[2] - cx1) * scale),
            min(crop_h * scale - 1, (pb[3] - cy1) * scale),
        ]
        dr.rectangle(pb_scaled, outline=(0, 150, 255), width=3)
        draw_label(dr, pb_scaled[0], pb_scaled[1] + 18, f"p {conf:.2f}", (0, 150, 255), font)

    cw, ch = left_crop.size
    header_h = 44
    canvas = Image.new("RGB", (cw * 2 + 8, ch + header_h), (24, 28, 32))
    canvas.paste(left_crop, (0, header_h))
    canvas.paste(right_crop, (cw + 8, header_h))
    dc = ImageDraw.Draw(canvas)
    status_txt = "matched" if is_matched else "needs_review"
    dc.text((6, 4), f"{img_path.name} | pid={gt_row['person_id']}", fill=(255, 255, 255), font=font)
    dc.text((6, 22), f"GT ({status_txt})", fill=(255, 160, 160) if not is_matched else (140, 240, 170), font=font)
    dc.text((cw + 14, 22), f"Zoom {scale}x (YOLO)", fill=(120, 220, 255), font=font)
    canvas.save(out_path, quality=95)


def read_yolo_txt_predictions(pred_dir: Path, img_name: str, img_w: int, img_h: int, person_cls_ids: set[int]):
    """Read Ultralytics save_txt+save_conf predictions back to pixel xyxy on the original image."""
    pred_img_path = pred_dir / img_name
    lbl_path = pred_dir / "labels" / f"{Path(img_name).stem}.txt"
    pred_boxes, pred_confs = [], []
    if not lbl_path.exists():
        if pred_img_path.exists():
            # Ultralytics omits .txt when an image ran successfully with 0 detections
            return pred_boxes, pred_confs
        raise FileNotFoundError(f"Missing prediction output for {img_name} in {pred_dir}")

    for line in lbl_path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        cls_id = int(float(parts[0]))
        if cls_id not in person_cls_ids:
            continue
        if len(parts) < 6:
            raise ValueError(f"Label line missing confidence score in {lbl_path}: {line}")
        xc, yc, bw, bh, conf = map(float, parts[1:6])
        x1 = (xc - bw / 2.0) * img_w
        y1 = (yc - bh / 2.0) * img_h
        x2 = (xc + bw / 2.0) * img_w
        y2 = (yc + bh / 2.0) * img_h
        pred_boxes.append([x1, y1, x2, y2])
        pred_confs.append(conf)
    return pred_boxes, pred_confs


def main():
    parser = argparse.ArgumentParser(description="Match YOLO26n person predictions against people_gt.csv (1-to-1).")
    parser.add_argument("--gt-csv", type=Path, default=Path("people_gt.csv"))
    parser.add_argument("--images-dir", type=Path, default=Path("images"))
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--imgsz", type=int, default=DEFAULT_IMGSZ)
    parser.add_argument("--conf", type=float, default=DEFAULT_CONF)
    parser.add_argument("--iou-thres", type=float, default=DEFAULT_IOU_MATCH)
    parser.add_argument(
        "--pred-dir",
        type=Path,
        default=Path("runs/detect/runs/pilot"),
        help="Existing Ultralytics predict output dir (with images + labels/*.txt).",
    )
    parser.add_argument(
        "--run-predict",
        action="store_true",
        help="Run YOLO inference in Python instead of reading --pred-dir.",
    )
    parser.add_argument("--predict-project", type=str, default="runs")
    parser.add_argument("--out-csv", type=Path, default=Path("candidates.csv"))
    parser.add_argument("--overlay-dir", type=Path, default=Path("overlays"))
    parser.add_argument("--config-log", type=Path, default=Path("run_config.txt"))
    args = parser.parse_args()

    args.overlay_dir.mkdir(parents=True, exist_ok=True)
    crops_dir = args.overlay_dir / "crops"
    crops_dir.mkdir(parents=True, exist_ok=True)
    font = load_font(size=13)

    with args.gt_csv.open("r", encoding="utf-8-sig", newline="") as f:
        gt_all = list(csv.DictReader(f))

    by_image = {}
    for row in gt_all:
        by_image.setdefault(row["image"], []).append(row)

    model = YOLO(args.model)
    person_cls_ids = {int(cid) for cid, cname in model.names.items() if cname == "person"}
    if not person_cls_ids:
        raise RuntimeError(f"Could not find class 'person' in model.names: {model.names}")

    out_rows = []
    image_summaries = []

    for img_name, gt_rows in sorted(by_image.items()):
        img_path = args.images_dir / img_name
        pred_boxes, pred_confs = [], []
        run_status = "ok"
        error_msg = ""

        try:
            if not img_path.exists():
                raise FileNotFoundError(f"Image not found: {img_path}")
            with Image.open(img_path) as im:
                img_w, img_h = im.size

            if args.run_predict:
                results = model.predict(
                    source=str(img_path),
                    imgsz=args.imgsz,
                    conf=args.conf,
                    save=True,
                    save_txt=True,
                    save_conf=True,
                    project=args.predict_project,
                    name="predict_run",
                    exist_ok=True,
                    verbose=False,
                )
                res = results[0]
                if res.boxes is not None and len(res.boxes) > 0:
                    for b, c, cl in zip(
                        res.boxes.xyxy.cpu().tolist(),
                        res.boxes.conf.cpu().tolist(),
                        res.boxes.cls.cpu().tolist(),
                    ):
                        if int(cl) in person_cls_ids:
                            pred_boxes.append([float(v) for v in b])
                            pred_confs.append(float(c))
            else:
                pred_boxes, pred_confs = read_yolo_txt_predictions(
                    args.pred_dir, img_name, img_w, img_h, person_cls_ids
                )

            if len(pred_boxes) == 0:
                run_status = "ok_no_person_pred"
        except Exception as exc:
            run_status = "run_error"
            error_msg = str(exc)

        gt_boxes = [[float(r["x1"]), float(r["y1"]), float(r["x2"]), float(r["y2"])] for r in gt_rows]
        matched, iou_mat = match_one_to_one(gt_boxes, pred_boxes, args.iou_thres)
        used_preds = {p_idx for p_idx, _ in matched.values()}

        if run_status != "run_error":
            draw_side_by_side(
                img_path,
                gt_rows,
                pred_boxes,
                pred_confs,
                matched,
                args.overlay_dir / f"{Path(img_name).stem}_compare.jpg",
                args.conf,
                args.imgsz,
                font,
            )

        small_rows_count = sum(1 for r in gt_rows if str(r["is_small"]) == "1")
        matched_small_count = sum(1 for idx, r in enumerate(gt_rows) if str(r["is_small"]) == "1" and idx in matched)
        image_summaries.append((img_name, run_status, len(gt_rows), small_rows_count, len(pred_boxes), matched_small_count))

        for i, r in enumerate(gt_rows):
            if str(r["is_small"]) != "1":
                continue

            box_h = float(r["y2"]) - float(r["y1"])
            img_h_val = float(r["image_h"])
            h_ratio = box_h / img_h_val if img_h_val > 0 else 0.0

            if run_status == "run_error":
                out_rows.append({
                    "image": img_name,
                    "person_id": r["person_id"],
                    "x1": r["x1"],
                    "y1": r["y1"],
                    "x2": r["x2"],
                    "y2": r["y2"],
                    "image_h": r["image_h"],
                    "box_h_ratio": f"{h_ratio:.4f}",
                    "run_status": run_status,
                    "auto_result": "run_error",
                    "iou": "",
                    "pred_conf": "",
                    "pred_box": "",
                    "num_gt_total": len(gt_rows),
                    "num_gt_small": small_rows_count,
                    "num_pred_person": 0,
                    "note": error_msg,
                })
                continue

            is_matched = i in matched
            draw_small_crop(
                img_path,
                r,
                gt_boxes[i],
                is_matched,
                pred_boxes,
                pred_confs,
                crops_dir / f"{Path(img_name).stem}_pid{r['person_id']}_{'matched' if is_matched else 'review'}.jpg",
                font,
            )

            if is_matched:
                p_idx, iou_val = matched[i]
                pb = [round(v, 2) for v in pred_boxes[p_idx]]
                out_rows.append({
                    "image": img_name,
                    "person_id": r["person_id"],
                    "x1": r["x1"],
                    "y1": r["y1"],
                    "x2": r["x2"],
                    "y2": r["y2"],
                    "image_h": r["image_h"],
                    "box_h_ratio": f"{h_ratio:.4f}",
                    "run_status": run_status,
                    "auto_result": "matched",
                    "iou": f"{iou_val:.4f}",
                    "pred_conf": f"{pred_confs[p_idx]:.4f}",
                    "pred_box": str(pb),
                    "num_gt_total": len(gt_rows),
                    "num_gt_small": small_rows_count,
                    "num_pred_person": len(pred_boxes),
                    "note": f"IoU>={args.iou_thres:.2f}",
                })
            else:
                best_unused_iou = 0.0
                best_unused_idx = None
                for j in range(len(pred_boxes)):
                    if j not in used_preds and iou_mat[i, j] > best_unused_iou:
                        best_unused_iou = float(iou_mat[i, j])
                        best_unused_idx = j

                if best_unused_idx is not None:
                    pb = [round(v, 2) for v in pred_boxes[best_unused_idx]]
                    p_conf = f"{pred_confs[best_unused_idx]:.4f}"
                    note = "unused_pred_iou_below_0.50"
                else:
                    pb = ""
                    p_conf = ""
                    max_any = float(iou_mat[i].max()) if len(pred_boxes) > 0 else 0.0
                    note = "overlaps_already_matched_pred" if max_any >= 0.05 else "no_overlapping_pred"

                out_rows.append({
                    "image": img_name,
                    "person_id": r["person_id"],
                    "x1": r["x1"],
                    "y1": r["y1"],
                    "x2": r["x2"],
                    "y2": r["y2"],
                    "image_h": r["image_h"],
                    "box_h_ratio": f"{h_ratio:.4f}",
                    "run_status": run_status,
                    "auto_result": "needs_review",
                    "iou": f"{best_unused_iou:.4f}",
                    "pred_conf": p_conf,
                    "pred_box": str(pb) if pb else "",
                    "num_gt_total": len(gt_rows),
                    "num_gt_small": small_rows_count,
                    "num_pred_person": len(pred_boxes),
                    "note": note,
                })

    fieldnames = [
        "image", "person_id", "x1", "y1", "x2", "y2", "image_h", "box_h_ratio",
        "run_status", "auto_result", "iou", "pred_conf", "pred_box",
        "num_gt_total", "num_gt_small", "num_pred_person", "note",
    ]
    with args.out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    matched_total = sum(1 for r in out_rows if r["auto_result"] == "matched")
    review_total = sum(1 for r in out_rows if r["auto_result"] == "needs_review")
    error_total = sum(1 for r in out_rows if r["auto_result"] == "run_error")
    pred_source = "python_api_predict" if args.run_predict else str(args.pred_dir)
    device_used = "cuda" if torch.cuda.is_available() else "cpu"

    summary_lines = [
        f"model={args.model}",
        f"imgsz={args.imgsz}",
        f"conf={args.conf}",
        f"iou_match={args.iou_thres}",
        f"person_cls_ids={sorted(person_cls_ids)}",
        f"prediction_source={pred_source}",
        f"device={device_used}",
        f"python={platform.python_version()}",
        f"ultralytics={ultralytics.__version__}",
        f"torch={torch.__version__}",
        f"images_processed={len(image_summaries)}",
        f"total_gt_all={len(gt_all)}",
        f"total_small_gt={len(out_rows)}",
        f"auto_matched={matched_total}",
        f"needs_review={review_total}",
        f"run_error={error_total}",
        "",
        "per_image_summary (image, run_status, gt_all, gt_small, pred_person, matched_small):",
    ]
    for item in image_summaries:
        summary_lines.append(f"  {item[0]} | {item[1]} | gt={item[2]} | small={item[3]} | pred_person={item[4]} | matched_small={item[5]}")
    args.config_log.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    print(
        f"Done! Wrote {len(out_rows)} small GT rows to {args.out_csv} "
        f"(matched={matched_total}, needs_review={review_total}, run_error={error_total})."
    )


if __name__ == "__main__":
    main()
