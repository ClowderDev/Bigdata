"""
Step 2: Tiền xử lý – Chuyển RDF triple sang Feature Matrix
===========================================================
Đọc file CSV triple, tạo vector đặc trưng cho mỗi thực thể.
Mỗi thực thể = 1 vector nhị phân, chiều = số predicate phổ biến.

Input:  data/rdf_triples.csv
Output: data/feature_matrix.npy
        data/entities.json
        data/predicates.json
"""

import os
import json
import numpy as np
import pandas as pd

INPUT_PATH   = os.path.join("data", "rdf_triples.csv")
OUTPUT_MATRIX = os.path.join("data", "feature_matrix.npy")
OUTPUT_ENTITIES = os.path.join("data", "entities.json")
OUTPUT_PREDICATES = os.path.join("data", "predicates.json")
OUTPUT_LABELS_TRUE = os.path.join("data", "true_labels.json")

# Bỏ qua predicate rdf:type vì nó là ground truth label, không phải feature
EXCLUDED_PREDICATES = {"rdf:type"}
# Số predicate phổ biến nhất sẽ dùng làm feature
TOP_K_PREDICATES = 25


def load_triples(path):
    df = pd.read_csv(path)
    print(f"  Đã đọc {len(df):,} triple từ {path}")
    return df


def extract_true_labels(df):
    """
    Lấy nhãn thật từ triple rdf:type (dùng để đánh giá sau này).
    Trả về dict: entity_uri -> group_name
    """
    type_df = df[df["predicate"] == "rdf:type"].copy()
    type_df["group"] = type_df["object"].str.replace("dbo:", "", regex=False)
    true_labels = dict(zip(type_df["subject"], type_df["group"]))
    return true_labels


def build_feature_matrix(df, top_k=TOP_K_PREDICATES):
    """
    Xây dựng ma trận đặc trưng:
    - Hàng = thực thể (subject)
    - Cột = predicate phổ biến
    - Giá trị = 1 nếu thực thể có predicate đó, 0 nếu không
    """
    # Lọc bỏ predicate không dùng
    df_feat = df[~df["predicate"].isin(EXCLUDED_PREDICATES)].copy()

    # Lấy top-K predicate phổ biến nhất
    top_predicates = (
        df_feat["predicate"].value_counts().head(top_k).index.tolist()
    )
    df_feat = df_feat[df_feat["predicate"].isin(top_predicates)]

    # Danh sách thực thể duy nhất
    entities = sorted(df_feat["subject"].unique().tolist())
    entity_index = {e: i for i, e in enumerate(entities)}

    # Tạo ma trận (N_entities x N_predicates), giá trị 0
    matrix = np.zeros((len(entities), len(top_predicates)), dtype=np.float32)

    # Điền 1 vào ô tương ứng
    pred_index = {p: j for j, p in enumerate(top_predicates)}
    for _, row in df_feat.iterrows():
        i = entity_index.get(row["subject"])
        j = pred_index.get(row["predicate"])
        if i is not None and j is not None:
            matrix[i, j] = 1.0

    return matrix, entities, top_predicates


def print_matrix_stats(matrix, entities, predicates):
    density = matrix.sum() / (matrix.shape[0] * matrix.shape[1])
    avg_predicates_per_entity = matrix.sum(axis=1).mean()

    print(f"  Số thực thể        : {len(entities):,}")
    print(f"  Số feature (pred.) : {len(predicates)}")
    print(f"  Kích thước matrix  : {matrix.shape[0]} x {matrix.shape[1]}")
    print(f"  Mật độ (density)   : {density:.3f}")
    print(f"  Avg pred/entity    : {avg_predicates_per_entity:.2f}")


def main():
    os.makedirs("data", exist_ok=True)

    print("=" * 50)
    print("Step 2: Tiền xử lý dữ liệu")
    print("=" * 50)

    # 1. Đọc dữ liệu
    df = load_triples(INPUT_PATH)

    # 2. Lấy nhãn thật (ground truth)
    true_labels = extract_true_labels(df)
    with open(OUTPUT_LABELS_TRUE, "w", encoding="utf-8") as f:
        json.dump(true_labels, f, indent=2)
    print(f"  Nhãn thật (groups) : {len(set(true_labels.values()))} nhóm")

    # 3. Xây dựng feature matrix
    matrix, entities, predicates = build_feature_matrix(df)

    # 4. In thống kê
    print_matrix_stats(matrix, entities, predicates)

    # 5. Lưu kết quả
    np.save(OUTPUT_MATRIX, matrix)
    with open(OUTPUT_ENTITIES, "w", encoding="utf-8") as f:
        json.dump(entities, f, indent=2)
    with open(OUTPUT_PREDICATES, "w", encoding="utf-8") as f:
        json.dump(predicates, f, indent=2)

    # 6. In top predicates
    print()
    print("  Top predicates được dùng làm feature:")
    for i, p in enumerate(predicates, 1):
        print(f"    {i:2d}. {p}")

    print()
    print(f"  Output lưu tại: data/")
    print()
    print("Chạy tiếp: python src\\step3_clustering.py")


if __name__ == "__main__":
    main()
