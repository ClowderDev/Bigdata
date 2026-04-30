"""
Step 4: Thực nghiệm truy vấn và đánh giá
==========================================
So sánh thời gian truy vấn có/không có phân cụm.
Đây là phần chứng minh đóng góp chính của đồ án.

Input:  data/rdf_triples.csv
        data/entities.json
        data/clustering_results.csv
        data/cluster_index_kmeans.json
        data/cluster_index_dbscan.json
        data/true_labels.json

Output: results/evaluation_report.txt
        results/query_time_comparison.png
        results/speedup_chart.png
"""

import os
import json
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Đường dẫn ────────────────────────────────────────────────
INPUT_TRIPLES     = os.path.join("data", "rdf_triples.csv")
INPUT_ENTITIES    = os.path.join("data", "entities.json")
INPUT_RESULTS_CSV = os.path.join("data", "clustering_results.csv")
INPUT_INDEX_KM    = os.path.join("data", "cluster_index_kmeans.json")
INPUT_INDEX_DB    = os.path.join("data", "cluster_index_dbscan.json")
INPUT_TRUE_LABELS = os.path.join("data", "true_labels.json")
RESULTS_DIR       = "results"

# Số lần lặp mỗi truy vấn để lấy trung bình (giảm noise đo lường)
N_RUNS = 20


# ── Định nghĩa các truy vấn thử nghiệm ──────────────────────
QUERIES = [
    {
        "id": "Q1",
        "name": "Truy vấn đơn – 1 predicate phổ biến",
        "description": "Lấy tất cả entity có dbo:birthPlace",
        "predicates": ["dbo:birthPlace"],
        "expected_group": None,   # kết quả rộng, nhiều nhóm
    },
    {
        "id": "Q2",
        "name": "Truy vấn đơn – predicate đặc trưng nhóm Scientist",
        "description": "Lấy tất cả entity có dbo:almaMater",
        "predicates": ["dbo:almaMater"],
        "expected_group": "Scientist",
    },
    {
        "id": "Q3",
        "name": "Truy vấn đơn – predicate đặc trưng nhóm Athlete",
        "description": "Lấy tất cả entity có dbo:sport",
        "predicates": ["dbo:sport"],
        "expected_group": "Athlete",
    },
    {
        "id": "Q4",
        "name": "Truy vấn kết hợp – 2 predicate đặc trưng Politician",
        "description": "Lấy entity có cả dbo:party VÀ dbo:office",
        "predicates": ["dbo:party", "dbo:office"],
        "expected_group": "Politician",
    },
    {
        "id": "Q5",
        "name": "Truy vấn kết hợp – 2 predicate đặc trưng Artist",
        "description": "Lấy entity có cả dbo:genre VÀ dbo:instrument",
        "predicates": ["dbo:genre", "dbo:instrument"],
        "expected_group": "Artist",
    },
    {
        "id": "Q6",
        "name": "Truy vấn kết hợp – 3 predicate đặc trưng Businessman",
        "description": "Lấy entity có dbo:company, dbo:industry VÀ dbo:title",
        "predicates": ["dbo:company", "dbo:industry", "dbo:title"],
        "expected_group": "Businessman",
    },
]


# ── Hàm truy vấn ─────────────────────────────────────────────

def query_baseline(df, predicates):
    """
    Phương pháp baseline: duyệt TOÀN BỘ dữ liệu (không phân cụm).
    """
    mask = df["predicate"].isin(predicates)
    if len(predicates) == 1:
        result = set(df[mask]["subject"].unique())
    else:
        # AND: entity phải có TẤT CẢ predicate
        entity_predicates = df[mask].groupby("subject")["predicate"].apply(set)
        required = set(predicates)
        result = set(e for e, preds in entity_predicates.items()
                     if required.issubset(preds))
    return result


# DBSCAN coverage threshold: chọn TOP-N clusters cho đến khi đủ X% entities của nhóm
DBSCAN_COVERAGE = 0.85


def query_with_cluster(df, predicates, cluster_index, entities_in_cluster):
    """
    Phương pháp có phân cụm: chỉ duyệt subset entity trong cụm được chọn.
    """
    df_sub = df[df["subject"].isin(entities_in_cluster)]
    mask = df_sub["predicate"].isin(predicates)
    if len(predicates) == 1:
        result = set(df_sub[mask]["subject"].unique())
    else:
        entity_predicates = df_sub[mask].groupby("subject")["predicate"].apply(set)
        required = set(predicates)
        result = set(e for e, preds in entity_predicates.items()
                     if required.issubset(preds))
    return result


def timed_query(fn, *args, n_runs=N_RUNS):
    """Chạy truy vấn N_RUNS lần, trả về (result, avg_time_ms)."""
    result = fn(*args)   # chạy 1 lần để lấy kết quả
    times = []
    for _ in range(n_runs):
        t0 = time.perf_counter()
        fn(*args)
        times.append((time.perf_counter() - t0) * 1000)  # ms
    return result, float(np.mean(times))


def compute_recall(result_clustered, result_baseline):
    """Recall = số kết quả đúng tìm được / tổng kết quả đúng."""
    if len(result_baseline) == 0:
        return 1.0
    return len(result_clustered & result_baseline) / len(result_baseline)


# ── Plotting ─────────────────────────────────────────────────

def plot_query_time_comparison(rows, save_path):
    """Grouped bar chart: Baseline vs K-Means vs DBSCAN cho từng query."""
    df = pd.DataFrame(rows)
    query_ids = df["query_id"].tolist()
    x = np.arange(len(query_ids))
    width = 0.25

    fig, ax = plt.subplots(figsize=(12, 5))
    bars1 = ax.bar(x - width, df["baseline_ms"], width, label="Baseline (no cluster)",
                   color="#e74c3c", alpha=0.85)
    bars2 = ax.bar(x,          df["kmeans_ms"],  width, label="K-Means cluster",
                   color="#3498db", alpha=0.85)
    bars3 = ax.bar(x + width,  df["dbscan_ms"],  width, label="DBSCAN cluster",
                   color="#2ecc71", alpha=0.85)

    ax.set_xlabel("Truy vấn")
    ax.set_ylabel("Thời gian trung bình (ms)")
    ax.set_title("So sánh thời gian truy vấn: Có và không có phân cụm")
    ax.set_xticks(x)
    ax.set_xticklabels(query_ids)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def plot_speedup(rows, save_path):
    """Bar chart speedup ratio của K-Means và DBSCAN so với Baseline."""
    df = pd.DataFrame(rows)
    query_ids = df["query_id"].tolist()
    x = np.arange(len(query_ids))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(x - width / 2, df["speedup_kmeans"], width,
           label="Speedup K-Means", color="#3498db", alpha=0.85)
    ax.bar(x + width / 2, df["speedup_dbscan"], width,
           label="Speedup DBSCAN",  color="#2ecc71", alpha=0.85)
    ax.axhline(y=1.0, color="red", linestyle="--", linewidth=1.2,
               label="Baseline (speedup=1)")

    ax.set_xlabel("Truy vấn")
    ax.set_ylabel("Speedup (lần nhanh hơn baseline)")
    ax.set_title("Speedup Ratio: Truy vấn có phân cụm so với không phân cụm")
    ax.set_xticks(x)
    ax.set_xticklabels(query_ids)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


# ── Main ─────────────────────────────────────────────────────

def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    print("=" * 60)
    print("Step 4: Thực nghiệm truy vấn")
    print("=" * 60)

    # 1. Tải dữ liệu
    df = pd.read_csv(INPUT_TRIPLES)
    with open(INPUT_ENTITIES, encoding="utf-8") as f:
        entities = json.load(f)
    clust_df = pd.read_csv(INPUT_RESULTS_CSV)
    with open(INPUT_INDEX_KM, encoding="utf-8") as f:
        index_km = json.load(f)
    with open(INPUT_INDEX_DB, encoding="utf-8") as f:
        index_db = json.load(f)
    with open(INPUT_TRUE_LABELS, encoding="utf-8") as f:
        true_labels_map = json.load(f)

    print(f"  Tổng triple: {len(df):,}")
    print(f"  Tổng entity: {len(entities):,}")
    print(f"  K-Means clusters: {len(index_km)}")
    print(f"  DBSCAN clusters : {len(index_db)}")
    print()

    # 2. Xây dựng tra cứu nhanh: entity -> cluster
    entity_to_km = dict(zip(clust_df["entity"], clust_df["kmeans_cluster"]))
    entity_to_db = dict(zip(clust_df["entity"], clust_df["dbscan_cluster"]))

    rows = []

    for q in QUERIES:
        print(f"  [{q['id']}] {q['name']}")

        predicates = q["predicates"]

        # ── Baseline ──────────────────────────────────────
        baseline_result, baseline_ms = timed_query(query_baseline, df, predicates)
        n_baseline = len(baseline_result)

        # ── K-Means: tìm cụm tốt nhất để query ───────────
        # Chiến lược: entity đại diện của cụm liên quan nhất
        # Dùng true_labels_map để chọn cụm có nhiều entity đúng nhóm
        if q["expected_group"]:
            # Tìm cụm K-Means nào chứa nhiều entity đúng nhóm nhất
            km_cluster_counts = {}
            for entity, cluster_id in entity_to_km.items():
                g = true_labels_map.get(entity, "")
                if g == q["expected_group"]:
                    km_cluster_counts[cluster_id] = km_cluster_counts.get(cluster_id, 0) + 1
            if km_cluster_counts:
                best_km_cluster = max(km_cluster_counts, key=km_cluster_counts.get)
            else:
                best_km_cluster = list(index_km.keys())[0]
        else:
            # Truy vấn rộng: dùng TẤT CẢ cụm → không tối ưu hơn baseline
            best_km_cluster = None

        if best_km_cluster is not None:
            km_entities = set(index_km[str(best_km_cluster)]["entities"])
            km_result, km_ms = timed_query(
                query_with_cluster, df, predicates, index_km, km_entities
            )
        else:
            km_result, km_ms = timed_query(query_baseline, df, predicates)

        # ── DBSCAN: chọn TOP-N clusters đủ DBSCAN_COVERAGE của nhóm ─
        if q["expected_group"]:
            db_cluster_counts = {}
            for entity, cluster_id in entity_to_db.items():
                if cluster_id == -1:
                    continue
                g = true_labels_map.get(entity, "")
                if g == q["expected_group"]:
                    db_cluster_counts[cluster_id] = db_cluster_counts.get(cluster_id, 0) + 1

            if db_cluster_counts:
                # Tổng entity của nhóm trong toàn bộ DBSCAN clusters
                total_in_group = sum(db_cluster_counts.values())
                target_count   = int(total_in_group * DBSCAN_COVERAGE)
                # Sắp xếp clusters theo entity count giảm dần
                sorted_clusters = sorted(db_cluster_counts.items(),
                                         key=lambda x: x[1], reverse=True)
                cumulative = 0
                selected_db_clusters = []
                for cid, cnt in sorted_clusters:
                    selected_db_clusters.append(cid)
                    cumulative += cnt
                    if cumulative >= target_count:
                        break
                db_entities = set()
                for cid in selected_db_clusters:
                    db_entities.update(index_db[str(cid)]["entities"])
                clusters_searched_db = len(selected_db_clusters)
            else:
                db_entities = set()
                clusters_searched_db = 0

            if db_entities:
                db_result, db_ms = timed_query(
                    query_with_cluster, df, predicates, index_db, db_entities
                )
            else:
                db_result, db_ms = timed_query(query_baseline, df, predicates)
                clusters_searched_db = len(index_db)
        else:
            db_result, db_ms = timed_query(query_baseline, df, predicates)
            clusters_searched_db = len(index_db)

        # ── Tính recall ───────────────────────────────────
        recall_km = compute_recall(km_result, baseline_result)
        recall_db = compute_recall(db_result, baseline_result)

        # ── Speedup ───────────────────────────────────────
        speedup_km = baseline_ms / km_ms if km_ms > 0 else 1.0
        speedup_db = baseline_ms / db_ms if db_ms > 0 else 1.0

        # ── Cluster Hit Ratio (CHR) ───────────────────────
        # CHR = clusters được tìm / tổng clusters (thấp hơn = hiệu quả hơn)
        clusters_searched_km = 1 if best_km_cluster is not None else len(index_km)
        chr_km = clusters_searched_km / len(index_km)
        chr_db = clusters_searched_db / len(index_db)

        print(f"    Baseline : {baseline_ms:.2f} ms  ({n_baseline} kết quả)")
        print(f"    K-Means  : {km_ms:.2f} ms  recall={recall_km:.2f}  speedup={speedup_km:.2f}x  CHR={chr_km:.2f}")
        print(f"    DBSCAN   : {db_ms:.2f} ms  recall={recall_db:.2f}  speedup={speedup_db:.2f}x  CHR={chr_db:.2f}  clusters={clusters_searched_db}/{len(index_db)}")
        print()

        rows.append({
            "query_id": q["id"],
            "query_name": q["name"],
            "predicates": ", ".join(predicates),
            "n_results_baseline": n_baseline,
            "baseline_ms": round(baseline_ms, 3),
            "kmeans_ms": round(km_ms, 3),
            "dbscan_ms": round(db_ms, 3),
            "speedup_kmeans": round(speedup_km, 2),
            "speedup_dbscan": round(speedup_db, 2),
            "recall_kmeans": round(recall_km, 3),
            "recall_dbscan": round(recall_db, 3),
            "chr_kmeans": round(chr_km, 3),
            "chr_dbscan": round(chr_db, 3),
        })

    # ── Lưu kết quả ─────────────────────────────────────
    results_df = pd.DataFrame(rows)
    results_df.to_csv(os.path.join(RESULTS_DIR, "query_results.csv"), index=False)

    # ── Vẽ biểu đồ ──────────────────────────────────────
    plot_query_time_comparison(rows, os.path.join(RESULTS_DIR, "query_time_comparison.png"))
    plot_speedup(rows, os.path.join(RESULTS_DIR, "speedup_chart.png"))
    print("  Đã lưu: results/query_time_comparison.png")
    print("  Đã lưu: results/speedup_chart.png")

    # ── Báo cáo tổng hợp ─────────────────────────────────
    avg_speedup_km = results_df["speedup_kmeans"].mean()
    avg_speedup_db = results_df["speedup_dbscan"].mean()
    avg_recall_km  = results_df["recall_kmeans"].mean()
    avg_recall_db  = results_df["recall_dbscan"].mean()
    avg_chr_km     = results_df["chr_kmeans"].mean()
    avg_chr_db     = results_df["chr_dbscan"].mean()

    report_lines = [
        "=" * 80,
        "BÁO CÁO THỰC NGHIỆM TRUY VẤN LOD",
        "=" * 80,
        "",
        f"{'Truy vấn':<6} {'Baseline':>10} {'K-Means':>10} {'DBSCAN':>10} {'Spd_KM':>8} {'Spd_DB':>8} {'Rec_KM':>8} {'Rec_DB':>8} {'CHR_KM':>8} {'CHR_DB':>8}",
        "-" * 90,
    ]
    for r in rows:
        report_lines.append(
            f"{r['query_id']:<6} {r['baseline_ms']:>9.2f}ms {r['kmeans_ms']:>9.2f}ms {r['dbscan_ms']:>9.2f}ms "
            f"{r['speedup_kmeans']:>7.2f}x {r['speedup_dbscan']:>7.2f}x "
            f"{r['recall_kmeans']:>8.3f} {r['recall_dbscan']:>8.3f} "
            f"{r['chr_kmeans']:>8.3f} {r['chr_dbscan']:>8.3f}"
        )
    report_lines += [
        "-" * 90,
        f"{'Avg':<6} {'':>10} {'':>10} {'':>10} {avg_speedup_km:>7.2f}x {avg_speedup_db:>7.2f}x {avg_recall_km:>8.3f} {avg_recall_db:>8.3f} {avg_chr_km:>8.3f} {avg_chr_db:>8.3f}",
        "",
        "Diễn giải:",
        "  Speedup  : số lần nhanh hơn baseline (>1 = có cải thiện)",
        "  Recall   : tỉ lệ kết quả đúng tìm được (1.0 = không mất kết quả)",
        f"  CHR      : Cluster Hit Ratio = clusters tìm / tổng clusters (thấp hơn = hiệu quả hơn)",
        f"  DBSCAN chọn top clusters đến khi đủ {DBSCAN_COVERAGE*100:.0f}% entities của nhóm mục tiêu.",
        "",
        "Kết luận:",
    ]
    if avg_speedup_km > 1.1 and avg_recall_km > 0.9:
        report_lines.append(f"  K-Means: CẢI THIỆN tốc độ {avg_speedup_km:.2f}x, recall={avg_recall_km:.3f}, CHR={avg_chr_km:.3f}.")
    elif avg_speedup_km > 1.0:
        report_lines.append(f"  K-Means: cải thiện nhẹ {avg_speedup_km:.2f}x, recall={avg_recall_km:.3f}, CHR={avg_chr_km:.3f}.")
    else:
        report_lines.append(f"  K-Means: chưa cải thiện tốc độ (avg {avg_speedup_km:.2f}x), recall={avg_recall_km:.3f}, CHR={avg_chr_km:.3f}.")

    if avg_speedup_db > 1.1 and avg_recall_db > 0.8:
        report_lines.append(f"  DBSCAN:  CẢI THIỆN tốc độ {avg_speedup_db:.2f}x, recall={avg_recall_db:.3f}, CHR={avg_chr_db:.3f} (top-N clusters, {DBSCAN_COVERAGE*100:.0f}% coverage).")
    else:
        report_lines.append(f"  DBSCAN:  tốc độ {avg_speedup_db:.2f}x, recall={avg_recall_db:.3f}, CHR={avg_chr_db:.3f} (top-N clusters, {DBSCAN_COVERAGE*100:.0f}% coverage).")

    report_text = "\n".join(report_lines)
    report_path = os.path.join(RESULTS_DIR, "evaluation_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print()
    print(report_text)
    print()
    print(f"  Đã lưu: results/evaluation_report.txt")
    print()
    print("=" * 60)
    print("Hoàn thành! Xem tất cả kết quả trong thư mục results/")
    print("=" * 60)


if __name__ == "__main__":
    main()
