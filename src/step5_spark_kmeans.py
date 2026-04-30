"""
Step 5: PySpark MLlib K-Means – So sanh voi Scikit-learn
=========================================================
Dung PySpark MLlib KMeans (local mode) de phan cum du lieu LOD Wikidata.
So sanh: thoi gian fit, Silhouette Score, do nhat quan nhan (ARI).

Yeu cau:
  - winutils.exe + hadoop.dll trong C:\\hadoop\\bin
  - HADOOP_HOME duoc set dung trong code

Input:  data/feature_matrix.npy
        data/entities.json
        data/clustering_results.csv

Output: data/cluster_index_spark.json
        results/spark_comparison.txt
        results/spark_vs_sklearn_clusters.png
        results/spark_vs_sklearn_bars.png
"""

import os
import sys
import json
import time
import hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score

# ── Cau hinh HADOOP_HOME truoc khi import PySpark ────────────
os.environ["HADOOP_HOME"]        = r"C:\hadoop"
os.environ["PATH"]               = r"C:\hadoop\bin;" + os.environ.get("PATH", "")
os.environ["PYSPARK_PYTHON"]     = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

INPUT_MATRIX      = os.path.join("data", "feature_matrix.npy")
INPUT_ENTITIES    = os.path.join("data", "entities.json")
INPUT_RESULTS_CSV = os.path.join("data", "clustering_results.csv")
RESULTS_DIR       = "results"
TMP_CSV           = os.path.abspath(os.path.join("data", "spark_kmeans_input.csv"))


# ── Tai du lieu ───────────────────────────────────────────────

def load_data():
    X = np.load(INPUT_MATRIX)
    with open(INPUT_ENTITIES, encoding="utf-8") as f:
        entities = json.load(f)
    clust_df = pd.read_csv(INPUT_RESULTS_CSV)
    return X, entities, clust_df


# ── Scikit-learn K-Means ──────────────────────────────────────

def run_sklearn_kmeans(X, k):
    t0 = time.perf_counter()
    km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
    labels = km.fit_predict(X)
    elapsed = time.perf_counter() - t0
    sil = silhouette_score(X, labels)
    return labels, elapsed, sil


# ── PySpark MLlib K-Means ─────────────────────────────────────

def run_spark_kmeans(X, k):
    """
    Chay PySpark MLlib KMeans qua CSV (khong dung createDataFrame/Python worker).
    Yeu cau: HADOOP_HOME=C:/hadoop, ten file khong bat dau bang ky tu _.
    """
    from pyspark.sql import SparkSession
    from pyspark.sql.types import DoubleType, StructType, StructField
    from pyspark.ml.feature import VectorAssembler
    from pyspark.ml.clustering import KMeans as SparkKMeans
    from pyspark.ml.evaluation import ClusteringEvaluator

    spark = (SparkSession.builder
             .appName("LOD-KMeans")
             .master("local[2]")
             .config("spark.driver.memory", "1g")
             .config("spark.sql.shuffle.partitions", "4")
             .config("spark.ui.showConsoleProgress", "false")
             .config("spark.sql.execution.arrow.pyspark.enabled", "false")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")

    # Buoc 1: ghi numpy -> CSV (ten khong co underscore dau)
    n_features = X.shape[1]
    feat_cols  = [f"f{i}" for i in range(n_features)]
    idx_col    = np.arange(len(X), dtype=np.float64).reshape(-1, 1)
    data_csv   = np.hstack([idx_col, X])
    header     = "idx," + ",".join(feat_cols)
    np.savetxt(TMP_CSV, data_csv, delimiter=",",
               header=header, comments="", fmt="%g")

    # Buoc 2: doc CSV (forward slash, explicit schema)
    schema = StructType(
        [StructField("idx", DoubleType(), True)] +
        [StructField(c,    DoubleType(), True) for c in feat_cols]
    )
    csv_path = TMP_CSV.replace("\\", "/")
    df = (spark.read
          .option("header", "true")
          .schema(schema)
          .csv(csv_path))

    # Buoc 3: VectorAssembler -> tao cot "features"
    asm = VectorAssembler(inputCols=feat_cols, outputCol="features")
    df  = asm.transform(df).select("idx", "features")

    # Buoc 4: KMeans fit (thuan JVM, khong Python worker)
    t0 = time.perf_counter()
    km_spark = SparkKMeans(k=k, seed=42, maxIter=50,
                            featuresCol="features", predictionCol="cluster")
    model    = km_spark.fit(df)
    df_pred  = model.transform(df)
    result_rows = df_pred.select("idx", "cluster").orderBy("idx").collect()
    elapsed = time.perf_counter() - t0

    # Buoc 5: Silhouette (thuan JVM)
    evaluator  = ClusteringEvaluator(
        predictionCol="cluster", featuresCol="features",
        metricName="silhouette", distanceMeasure="squaredEuclidean")
    silhouette = evaluator.evaluate(df_pred)

    spark.stop()
    if os.path.exists(TMP_CSV):
        os.remove(TMP_CSV)

    labels = np.array([r["cluster"] for r in result_rows])
    return labels, elapsed, silhouette


# ── Cluster Index ─────────────────────────────────────────────

def build_cluster_index(entities, labels):
    index = {}
    for entity, label in zip(entities, labels):
        key = int(label)
        if key not in index:
            index[key] = {"entities": [], "hash": ""}
        index[key]["entities"].append(entity)
    for cid in index:
        payload = json.dumps(index[cid]["entities"], sort_keys=True)
        index[cid]["hash"] = hashlib.sha256(payload.encode()).hexdigest()
    return index


# ── Bieu do ───────────────────────────────────────────────────

def plot_comparison(X, sklearn_labels, spark_labels,
                    sklearn_sil, spark_sil,
                    sklearn_time, spark_time, save_path):
    from sklearn.decomposition import PCA
    pca   = PCA(n_components=2, random_state=42)
    X_2d  = pca.fit_transform(X)
    exp   = pca.explained_variance_ratio_.sum() * 100
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    s0 = axes[0].scatter(X_2d[:, 0], X_2d[:, 1],
                         c=sklearn_labels, cmap="tab10", s=15, alpha=0.7)
    axes[0].set_title(
        f"Scikit-learn K-Means\n"
        f"Silhouette={sklearn_sil:.4f} | Fit={sklearn_time*1000:.1f}ms", fontsize=11)
    axes[0].set_xlabel("PC1"); axes[0].set_ylabel("PC2")
    plt.colorbar(s0, ax=axes[0])

    s1 = axes[1].scatter(X_2d[:, 0], X_2d[:, 1],
                         c=spark_labels, cmap="tab10", s=15, alpha=0.7)
    axes[1].set_title(
        f"PySpark MLlib K-Means\n"
        f"Silhouette={spark_sil:.4f} | Fit={spark_time*1000:.1f}ms", fontsize=11)
    axes[1].set_xlabel("PC1"); axes[1].set_ylabel("PC2")
    plt.colorbar(s1, ax=axes[1])

    fig.suptitle(
        f"Scikit-learn vs PySpark MLlib K-Means – LOD Wikidata\n"
        f"(PCA 2D – giu {exp:.1f}% phuong sai)", fontsize=12)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"  Da luu: {save_path}")


def plot_bar_comparison(sklearn_time, spark_time,
                        sklearn_sil, spark_sil, save_path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    names  = ["Scikit-learn", "PySpark MLlib"]
    colors = ["#3498db", "#e67e22"]

    times_ms = [sklearn_time * 1000, spark_time * 1000]
    axes[0].bar(names, times_ms, color=colors, width=0.4)
    axes[0].set_ylabel("Thoi gian fit (ms)")
    axes[0].set_title("So sanh thoi gian fit K-Means")
    axes[0].grid(True, axis="y", alpha=0.3)
    for i, v in enumerate(times_ms):
        axes[0].text(i, v + max(times_ms) * 0.03,
                     f"{v:.1f}ms", ha="center", fontsize=11)

    sils = [sklearn_sil, spark_sil]
    axes[1].bar(names, sils, color=colors, width=0.4)
    axes[1].set_ylabel("Silhouette Score")
    axes[1].set_title("So sanh Silhouette Score")
    axes[1].set_ylim(0, 1)
    axes[1].grid(True, axis="y", alpha=0.3)
    for i, v in enumerate(sils):
        axes[1].text(i, v + 0.02, f"{v:.4f}", ha="center", fontsize=11)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"  Da luu: {save_path}")


# ── Main ──────────────────────────────────────────────────────

def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    print("=" * 60)
    print("Step 5: PySpark MLlib K-Means vs Scikit-learn")
    print("=" * 60)

    X, entities, clust_df = load_data()
    print(f"  Feature matrix : {X.shape}")
    k = int(clust_df["kmeans_cluster"].nunique())
    print(f"  So cum k        : {k}  (lay tu ket qua step3)\n")

    # Scikit-learn
    print("[Scikit-learn K-Means]")
    sklearn_labels, sklearn_time, sklearn_sil = run_sklearn_kmeans(X, k)
    print(f"  Thoi gian fit   : {sklearn_time*1000:.2f} ms")
    print(f"  Silhouette Score: {sklearn_sil:.4f}\n")

    # PySpark
    print("[PySpark MLlib K-Means]  (khoi dong Spark ~10-20s...)")
    spark_labels, spark_time, spark_sil = run_spark_kmeans(X, k)
    print(f"  Thoi gian fit   : {spark_time*1000:.2f} ms  (bao gom overhead JVM)")
    print(f"  Silhouette Score: {spark_sil:.4f}\n")

    # ARI
    ari = adjusted_rand_score(sklearn_labels, spark_labels)
    print(f"[Adjusted Rand Index]")
    print(f"  ARI (sklearn vs spark): {ari:.4f}")
    print(f"  (1.0 = giong het, 0.0 = ngau nhien)\n")

    overhead = spark_time / sklearn_time if sklearn_time > 0 else 0

    # Luu cluster index
    index_spark = build_cluster_index(entities, spark_labels)
    out_index = os.path.join("data", "cluster_index_spark.json")
    with open(out_index, "w", encoding="utf-8") as f:
        json.dump(index_spark, f, indent=2)
    print(f"  Da luu: {out_index}")

    # Bieu do
    plot_comparison(
        X, sklearn_labels, spark_labels,
        sklearn_sil, spark_sil, sklearn_time, spark_time,
        os.path.join(RESULTS_DIR, "spark_vs_sklearn_clusters.png"))
    plot_bar_comparison(
        sklearn_time, spark_time, sklearn_sil, spark_sil,
        os.path.join(RESULTS_DIR, "spark_vs_sklearn_bars.png"))

    # Bao cao
    ari_comment = ("rat giong nhau" if ari > 0.8
                   else ("tuong doi nhat quan" if ari > 0.5 else "khac biet"))
    report = "\n".join([
        "=" * 65,
        "SO SANH SCIKIT-LEARN vs PYSPARK MLlib K-MEANS",
        "=" * 65,
        "",
        f"{'Chi so':<32} {'Scikit-learn':>14} {'PySpark MLlib':>14}",
        "-" * 62,
        f"{'Thoi gian fit (ms)':<32} {sklearn_time*1000:>13.2f} {spark_time*1000:>13.2f}",
        f"{'Silhouette Score':<32} {sklearn_sil:>14.4f} {spark_sil:>14.4f}",
        f"{'So cum (k)':<32} {k:>14} {k:>14}",
        f"{'ARI (nhat quan nhan)':<32} {ari:>14.4f}",
        "-" * 62,
        "",
        "Nhan xet:",
        f"  1. Silhouette: sklearn={sklearn_sil:.4f}, spark={spark_sil:.4f}",
        f"     -> Chat luong phan cum {'tuong duong' if abs(sklearn_sil-spark_sil)<0.05 else 'co sai khac nho'}.",
        f"  2. PySpark {'nhanh hon' if spark_time<sklearn_time else 'cham hon'} {abs(overhead-1)*100:.1f}% so sklearn.",
        f"     -> {'Spark co parallel advantage tren dataset nay.' if spark_time<sklearn_time else 'Overhead JVM + CSV I/O lon hon loi ich song song (dataset nho).'}",
        f"  3. ARI = {ari:.4f} -> ket qua phan cum {ari_comment}.",
        "",
        "Y nghia voi bai toan LOD:",
        "  Scikit-learn: phu hop dataset nho (<100K entity).",
        "  PySpark MLlib: can thiet khi scale len dataset LOD thuc te",
        "  (DBpedia full: 4.58B triple, Wikidata: >100M entity).",
        "  Ca 2 tao Cluster Index voi SHA-256 hash theo kien truc BCLOD.",
    ])
    report_path = os.path.join(RESULTS_DIR, "spark_comparison.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print()
    print(report)
    print()
    print(f"  Da luu: {report_path}")
    print()
    print("=" * 60)
    print("Step 5 hoan thanh! Toan bo pipeline OK.")
    print("=" * 60)


if __name__ == "__main__":
    main()
