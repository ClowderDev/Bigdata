"""
Step 3: Phân cụm K-Means và DBSCAN
====================================
So sánh 2 thuật toán trên cùng bộ dữ liệu RDF.
Xuất kết quả phân cụm, chỉ số chất lượng, biểu đồ và cluster index.

Input:  data/feature_matrix.npy
        data/entities.json
        data/predicates.json
        data/true_labels.json

Output: data/cluster_index_kmeans.json
        data/cluster_index_dbscan.json
        data/clustering_results.csv
        results/elbow_curve.png
        results/kdistance.png
        results/cluster_viz.png
        results/clustering_comparison.txt
"""

import os
import json
import time
import hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # chạy không cần GUI
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import normalize

# ── Đường dẫn ──────────────────────────────────────────────────
INPUT_MATRIX     = os.path.join("data", "feature_matrix.npy")
INPUT_ENTITIES   = os.path.join("data", "entities.json")
INPUT_PREDICATES = os.path.join("data", "predicates.json")
INPUT_TRUE_LABELS = os.path.join("data", "true_labels.json")

OUT_INDEX_KMEANS = os.path.join("data", "cluster_index_kmeans.json")
OUT_INDEX_DBSCAN = os.path.join("data", "cluster_index_dbscan.json")
OUT_RESULTS_CSV  = os.path.join("data", "clustering_results.csv")

RESULTS_DIR = "results"


# ── Hàm tiện ích ───────────────────────────────────────────────

def load_data():
    X = np.load(INPUT_MATRIX)
    with open(INPUT_ENTITIES, encoding="utf-8") as f:
        entities = json.load(f)
    with open(INPUT_PREDICATES, encoding="utf-8") as f:
        predicates = json.load(f)
    with open(INPUT_TRUE_LABELS, encoding="utf-8") as f:
        true_labels = json.load(f)
    return X, entities, predicates, true_labels


def build_cluster_index(entities, labels):
    """
    Xây dựng dict: cluster_id → {entities: [...], hash: "sha256..."}
    Hash mô phỏng cơ chế toàn vẹn của blockchain.
    Cluster -1 (DBSCAN noise) được gọi là "noise".
    """
    index = {}
    for entity, label in zip(entities, labels):
        key = int(label)
        if key not in index:
            index[key] = {"entities": [], "hash": ""}
        index[key]["entities"].append(entity)

    for cluster_id in index:
        content = str(sorted(index[cluster_id]["entities"])).encode()
        index[cluster_id]["hash"] = hashlib.sha256(content).hexdigest()

    return index


def compute_metrics(X, labels, name):
    """Tính Silhouette và Davies-Bouldin, bỏ qua noise (-1)."""
    mask = labels != -1
    n_clusters = len(set(labels[mask]))
    n_noise = (labels == -1).sum()

    if n_clusters < 2:
        return {"algorithm": name, "n_clusters": n_clusters,
                "n_noise": n_noise, "silhouette": None, "davies_bouldin": None}

    sil = silhouette_score(X[mask], labels[mask])
    db  = davies_bouldin_score(X[mask], labels[mask])
    return {
        "algorithm": name,
        "n_clusters": n_clusters,
        "n_noise": int(n_noise),
        "silhouette": round(float(sil), 4),
        "davies_bouldin": round(float(db), 4),
    }


# ── K-Means ─────────────────────────────────────────────────────

def run_kmeans_elbow(X, k_range=range(2, 16)):
    """Vẽ Elbow curve và trả về inertia cho từng k."""
    inertias = []
    for k in k_range:
        km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
        km.fit(X)
        inertias.append(km.inertia_)
    return list(k_range), inertias


def find_elbow_k(inertias, k_range):
    """Tìm điểm khuỷu (elbow) tự động bằng phương pháp khoảng cách điểm-đường thẳng."""
    x1, y1 = k_range[0], inertias[0]
    x2, y2 = k_range[-1], inertias[-1]
    distances = []
    for i, (k, iner) in enumerate(zip(k_range, inertias)):
        # Khoảng cách từ điểm (k, iner) đến đường thẳng (x1,y1)-(x2,y2)
        num = abs((y2 - y1) * k - (x2 - x1) * iner + x2 * y1 - y2 * x1)
        den = ((y2 - y1) ** 2 + (x2 - x1) ** 2) ** 0.5
        distances.append(num / den if den != 0 else 0)
    return k_range[distances.index(max(distances))]


def run_kmeans(X, k):
    t0 = time.perf_counter()
    km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
    labels = km.fit_predict(X)
    elapsed = time.perf_counter() - t0
    return labels, elapsed


# ── DBSCAN ──────────────────────────────────────────────────────

def run_dbscan_kdistance(X_norm, k=5):
    """Tính k-distance để gợi ý eps."""
    nbrs = NearestNeighbors(n_neighbors=k, metric="cosine").fit(X_norm)
    distances, _ = nbrs.kneighbors(X_norm)
    k_dist = np.sort(distances[:, -1])
    return k_dist


def suggest_eps(k_dist):
    """
    Gợi ý eps tại điểm gãy của k-distance graph.
    Dùng phương pháp knee detection dựa trên percentile:
    - Bỏ qua phần đầu có khoảng cách = 0 (điểm trùng nhau)
    - Lấy điểm gãy ở vùng 75–95 percentile của phần còn lại
    - Luôn đảm bảo eps > 0
    """
    MIN_EPS = 0.05  # eps tối thiểu để DBSCAN chạy được

    # Lọc bỏ giá trị 0
    nonzero = k_dist[k_dist > 0]
    if len(nonzero) == 0:
        return MIN_EPS

    # Lấy gradient trên phần nonzero
    grad = np.gradient(nonzero)
    # Tìm điểm có gradient lớn nhất (điểm gãy)
    knee_idx = np.argmax(grad)
    eps_candidate = float(nonzero[knee_idx])

    # Nếu giá trị tại knee quá nhỏ, dùng percentile 85 làm fallback
    if eps_candidate <= MIN_EPS:
        eps_candidate = float(np.percentile(nonzero, 85))

    # Đảm bảo eps >= MIN_EPS
    eps_candidate = max(eps_candidate, MIN_EPS)
    return round(eps_candidate, 3)


def run_dbscan(X_norm, eps, min_samples=5):
    # Đảm bảo eps hợp lệ trước khi truyền vào sklearn
    eps = max(float(eps), 1e-4)
    t0 = time.perf_counter()
    db = DBSCAN(eps=eps, min_samples=min_samples, metric="cosine")
    labels = db.fit_predict(X_norm)
    elapsed = time.perf_counter() - t0
    return labels, elapsed


# ── Trực quan hóa ───────────────────────────────────────────────

def plot_elbow(k_range, inertias, optimal_k, save_path):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(k_range, inertias, "bo-", linewidth=2, markersize=6)
    ax.axvline(x=optimal_k, color="red", linestyle="--",
               label=f"Elbow tại k={optimal_k}")
    ax.set_xlabel("Số cụm (k)", fontsize=12)
    ax.set_ylabel("Inertia (SSE)", fontsize=12)
    ax.set_title("Elbow Method – Tìm số cụm tối ưu cho K-Means", fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def plot_kdistance(k_dist, suggested_eps, save_path):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(k_dist, linewidth=1.5, color="steelblue")
    ax.axhline(y=suggested_eps, color="red", linestyle="--",
               label=f"Gợi ý eps = {suggested_eps}")
    ax.set_xlabel("Điểm dữ liệu (sắp xếp theo khoảng cách)", fontsize=12)
    ax.set_ylabel("Khoảng cách tới neighbour thứ 5", fontsize=12)
    ax.set_title("k-Distance Graph – Chọn eps cho DBSCAN", fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def plot_cluster_comparison(X, kmeans_labels, dbscan_labels,
                            km_metrics, db_metrics, save_path):
    pca = PCA(n_components=2, random_state=42)
    X_2d = pca.fit_transform(X)
    explained = pca.explained_variance_ratio_.sum() * 100

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # K-Means
    scatter0 = axes[0].scatter(
        X_2d[:, 0], X_2d[:, 1],
        c=kmeans_labels, cmap="tab10", s=8, alpha=0.6
    )
    axes[0].set_title(
        f"K-Means (k={km_metrics['n_clusters']})\n"
        f"Silhouette={km_metrics['silhouette']}  "
        f"Davies-Bouldin={km_metrics['davies_bouldin']}",
        fontsize=11,
    )
    axes[0].set_xlabel(f"PC1")
    axes[0].set_ylabel(f"PC2")
    plt.colorbar(scatter0, ax=axes[0])

    # DBSCAN
    scatter1 = axes[1].scatter(
        X_2d[:, 0], X_2d[:, 1],
        c=dbscan_labels, cmap="tab10", s=8, alpha=0.6
    )
    n_noise = db_metrics["n_noise"]
    axes[1].set_title(
        f"DBSCAN (k={db_metrics['n_clusters']}, noise={n_noise})\n"
        f"Silhouette={db_metrics['silhouette']}  "
        f"Davies-Bouldin={db_metrics['davies_bouldin']}",
        fontsize=11,
    )
    axes[1].set_xlabel("PC1")
    axes[1].set_ylabel("PC2")
    plt.colorbar(scatter1, ax=axes[1])

    fig.suptitle(
        f"So sánh K-Means và DBSCAN trên dữ liệu RDF\n"
        f"(PCA 2D – giữ {explained:.1f}% phương sai)",
        fontsize=13,
    )
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


# ── Main ─────────────────────────────────────────────────────────

def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs("data", exist_ok=True)

    print("=" * 55)
    print("Step 3: Phân cụm K-Means và DBSCAN")
    print("=" * 55)

    # 1. Tải dữ liệu
    X, entities, predicates, true_labels = load_data()
    X_norm = normalize(X, norm="l2")   # dùng cho DBSCAN (cosine distance)
    print(f"  Feature matrix loaded: {X.shape}")

    # ── K-Means ─────────────────────────────────────────
    print("\n[K-Means]")
    k_range, inertias = run_kmeans_elbow(X)
    optimal_k = find_elbow_k(inertias, k_range)
    print(f"  Elbow method → k tối ưu = {optimal_k}")

    plot_elbow(k_range, inertias, optimal_k,
               os.path.join(RESULTS_DIR, "elbow_curve.png"))
    print(f"  Đã lưu: results/elbow_curve.png")

    kmeans_labels, km_time = run_kmeans(X, optimal_k)
    km_metrics = compute_metrics(X, kmeans_labels, "K-Means")
    km_metrics["fit_time_sec"] = round(km_time, 3)
    print(f"  Thời gian fit       : {km_time:.3f}s")
    print(f"  Số cụm tạo ra       : {km_metrics['n_clusters']}")
    print(f"  Silhouette Score    : {km_metrics['silhouette']}  (↑ càng cao càng tốt, max=1)")
    print(f"  Davies-Bouldin      : {km_metrics['davies_bouldin']}  (↓ càng thấp càng tốt)")

    # ── DBSCAN ──────────────────────────────────────────
    print("\n[DBSCAN]")
    k_dist = run_dbscan_kdistance(X_norm)
    suggested_eps = suggest_eps(k_dist)
    print(f"  k-distance → eps gợi ý = {suggested_eps}")

    plot_kdistance(k_dist, suggested_eps,
                   os.path.join(RESULTS_DIR, "kdistance.png"))
    print(f"  Đã lưu: results/kdistance.png")

    dbscan_labels, db_time = run_dbscan(X_norm, eps=suggested_eps)
    db_metrics = compute_metrics(X_norm, dbscan_labels, "DBSCAN")
    db_metrics["fit_time_sec"] = round(db_time, 3)
    print(f"  Thời gian fit       : {db_time:.3f}s")
    print(f"  Số cụm tạo ra       : {db_metrics['n_clusters']}")
    print(f"  Noise points        : {db_metrics['n_noise']}")
    if db_metrics["silhouette"] is not None:
        print(f"  Silhouette Score    : {db_metrics['silhouette']}  (bỏ noise)")
        print(f"  Davies-Bouldin      : {db_metrics['davies_bouldin']}  (bỏ noise)")

    # ── Biểu đồ so sánh ──────────────────────────────────
    print("\n[Trực quan hóa]")
    plot_cluster_comparison(
        X, kmeans_labels, dbscan_labels,
        km_metrics, db_metrics,
        os.path.join(RESULTS_DIR, "cluster_viz.png"),
    )
    print("  Đã lưu: results/cluster_viz.png")

    # ── Cluster Index ─────────────────────────────────────
    print("\n[Xây dựng Cluster Index]")
    index_km = build_cluster_index(entities, kmeans_labels)
    index_db = build_cluster_index(entities, dbscan_labels)

    with open(OUT_INDEX_KMEANS, "w", encoding="utf-8") as f:
        json.dump(index_km, f, indent=2)
    with open(OUT_INDEX_DBSCAN, "w", encoding="utf-8") as f:
        json.dump(index_db, f, indent=2)
    print(f"  Đã lưu: data/cluster_index_kmeans.json")
    print(f"  Đã lưu: data/cluster_index_dbscan.json")

    # ── Lưu kết quả CSV ──────────────────────────────────
    results_rows = []
    for e, km_lbl, db_lbl in zip(entities, kmeans_labels, dbscan_labels):
        true_group = true_labels.get(e, "unknown")
        results_rows.append({
            "entity": e,
            "true_group": true_group,
            "kmeans_cluster": int(km_lbl),
            "dbscan_cluster": int(db_lbl),
        })
    pd.DataFrame(results_rows).to_csv(OUT_RESULTS_CSV, index=False)
    print(f"  Đã lưu: data/clustering_results.csv")

    # ── Báo cáo so sánh ──────────────────────────────────
    report_path = os.path.join(RESULTS_DIR, "clustering_comparison.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=" * 55 + "\n")
        f.write("KẾT QUẢ SO SÁNH K-MEANS VÀ DBSCAN\n")
        f.write("=" * 55 + "\n\n")

        f.write(f"{'Chỉ số':<25} {'K-Means':>12} {'DBSCAN':>12}\n")
        f.write("-" * 51 + "\n")
        f.write(f"{'Số cụm':<25} {km_metrics['n_clusters']:>12} {db_metrics['n_clusters']:>12}\n")
        f.write(f"{'Noise points':<25} {'0':>12} {db_metrics['n_noise']:>12}\n")
        f.write(f"{'Silhouette Score':<25} {str(km_metrics['silhouette']):>12} {str(db_metrics['silhouette']):>12}\n")
        f.write(f"{'Davies-Bouldin':<25} {str(km_metrics['davies_bouldin']):>12} {str(db_metrics['davies_bouldin']):>12}\n")
        f.write(f"{'Thời gian fit (s)':<25} {km_metrics['fit_time_sec']:>12} {db_metrics['fit_time_sec']:>12}\n")
        f.write("\n")
        f.write("Diễn giải:\n")
        f.write("  Silhouette Score: -1 đến 1, càng cao càng tốt (>0.5 là tốt)\n")
        f.write("  Davies-Bouldin  : >= 0, càng thấp càng tốt (<1 là tốt)\n")

    print(f"\n  Đã lưu báo cáo: results/clustering_comparison.txt")

    print("\n" + "=" * 55)
    print("Tóm tắt kết quả:")
    print(f"  K-Means  → {km_metrics['n_clusters']} cụm | Silhouette={km_metrics['silhouette']} | DBI={km_metrics['davies_bouldin']}")
    print(f"  DBSCAN   → {db_metrics['n_clusters']} cụm | Silhouette={db_metrics['silhouette']} | DBI={db_metrics['davies_bouldin']} | Noise={db_metrics['n_noise']}")
    print()
    print("Chạy tiếp: python src\\step4_evaluation.py")


if __name__ == "__main__":
    main()
