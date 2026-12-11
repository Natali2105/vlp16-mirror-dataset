import os
import glob
import csv
import numpy as np

def segment_ransac_svd(points, roi=(1.7, 2.3, -0.26, 0.26, -0.26, 0.26), thresh=0.08, iters=80):
    x1, x2, y1, y2, z1, z2 = roi
    mask = (
        (points[:, 0] >= x1) & (points[:, 0] <= x2) &
        (points[:, 1] >= y1) & (points[:, 1] <= y2) &
        (points[:, 2] >= z1) & (points[:, 2] <= z2)
    )
    roi_pts = points[mask]
    if len(roi_pts) < 5:
        return roi_pts, float("nan")

    xyz = roi_pts[:, :3]
    best_inliers = np.ones(len(xyz), dtype=bool)
    if len(xyz) >= 10:
        best_cnt = 0
        for _ in range(iters):
            idx = np.random.choice(len(xyz), 3, replace=False)
            p0, p1, p2 = xyz[idx]
            n = np.cross(p1 - p0, p2 - p0)
            norm = np.linalg.norm(n)
            if norm < 1e-6:
                continue
            n /= norm
            inl = np.abs((xyz - p0) @ n) < thresh
            cnt = int(np.sum(inl))
            if cnt > best_cnt:
                best_cnt = cnt
                best_inliers = inl

    clean_pts = roi_pts[best_inliers]
    if len(clean_pts) < 3:
        return clean_pts, float("nan")

    c_xyz = clean_pts[:, :3]
    center = np.mean(c_xyz, axis=0)
    _, _, vh = np.linalg.svd(c_xyz - center, full_matrices=False)
    normal = vh[-1]
    err = np.abs((c_xyz - center) @ normal)
    rmse_mm = float(np.sqrt(np.mean(err ** 2)) * 1000.0)
    return clean_pts, rmse_mm

def process_all(raw_root="../1_raw_dataset", out_root="../3_processed_dataset"):
    targets = ["white", "gray", "black"]
    modes = ["direct", "mirror_30", "mirror_45", "mirror_60"]
    clean_clouds_dir = os.path.join(out_root, "segmented_clouds")
    os.makedirs(clean_clouds_dir, exist_ok=True)

    summary = []
    frame_records = []
    nominal_rays = 73.0

    for target in targets:
        for mode in modes:
            in_files = sorted(glob.glob(os.path.join(raw_root, target, mode, "*.csv")))
            out_mode_dir = os.path.join(clean_clouds_dir, target, mode)
            os.makedirs(out_mode_dir, exist_ok=True)

            ints, rmses, losses = [], [], []
            for i, fp in enumerate(in_files):
                raw = np.loadtxt(fp, delimiter=",", skiprows=1)
                clean, rmse = segment_ransac_svd(raw)

                out_fp = os.path.join(out_mode_dir, f"clean_frame_{i:03d}.csv")
                with open(out_fp, "w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow(["x", "y", "z", "intensity", "ring"])
                    w.writerows(clean)

                mean_i = float(np.mean(clean[:, 3])) if len(clean) > 0 else 0.0
                loss_p = max(0.0, (1.0 - len(clean) / nominal_rays) * 100.0)

                if len(clean) > 0:
                    ints.append(mean_i)
                    if not np.isnan(rmse):
                        rmses.append(rmse)
                losses.append(loss_p)

                frame_records.append({
                    "target": target,
                    "mode": mode,
                    "frame_id": i,
                    "valid_points": len(clean),
                    "mean_intensity": round(mean_i, 2),
                    "rmse_mm": round(rmse, 2) if not np.isnan(rmse) else "",
                    "point_loss_pct": round(loss_p, 2)
                })

            summary.append({
                "target": target,
                "mode": mode,
                "frames": len(in_files),
                "mean_intensity": round(float(np.mean(ints)), 1),
                "rmse_mm": round(float(np.mean(rmses)), 1),
                "point_loss_pct": round(float(np.mean(losses)), 1)
            })

    with open(os.path.join(out_root, "all_frames_metrics.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["target", "mode", "frame_id", "valid_points", "mean_intensity", "rmse_mm", "point_loss_pct"])
        w.writeheader()
        w.writerows(frame_records)

    with open(os.path.join(out_root, "final_summary_table.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["target", "mode", "frames", "mean_intensity", "rmse_mm", "point_loss_pct"])
        w.writeheader()
        w.writerows(summary)

    return summary

if __name__ == "__main__":
    for row in process_all():
        print(row)
