# Hướng dẫn thực hiện đồ án – Implementation Roadmap

> File này dành cho cả nhóm và cho AI assistant.  
> Mỗi bước có đủ: mục tiêu, công cụ, code mẫu định hướng, và kết quả cần đạt.

---

## Tổng quan pipeline

```
[DBpedia/Wikidata]
      ↓ SPARQL / dump file
[Raw RDF Triples]
      ↓ rdflib / SPARQLWrapper
[DataFrame: (subject, predicate, object)]
      ↓ pandas, sklearn preprocessing
[Feature Matrix: mỗi thực thể = 1 vector]
      ↓ K-Means / DBSCAN (scikit-learn)
[Clusters + Labels]
      ↓ dict/JSON index
[Cluster Index: {cluster_id → list of entities}]
      ↓ query engine
[Truy vấn: chỉ tìm trong cụm liên quan]
      ↓ so sánh thời gian
[Kết quả thực nghiệm]
```

---

## Bước 1: Thu thập dữ liệu RDF

### Lựa chọn dataset

**Khuyến nghị:** DBpedia – subset về "Person" hoặc "City"

**Cách 1 – Truy vấn SPARQL endpoint (online):**

```python
from SPARQLWrapper import SPARQLWrapper, JSON

sparql = SPARQLWrapper("https://dbpedia.org/sparql")
sparql.setQuery("""
    SELECT ?person ?birthPlace ?nationality ?occupation
    WHERE {
        ?person a dbo:Person .
        ?person dbo:birthPlace ?birthPlace .
        OPTIONAL { ?person dbo:nationality ?nationality }
        OPTIONAL { ?person dbo:occupation ?occupation }
    }
    LIMIT 5000
""")
sparql.setReturnFormat(JSON)
results = sparql.query().convert()
```

**Cách 2 – Tải file dump (offline, khuyến nghị cho stability):**

- Tải từ: https://databus.dbpedia.org/dbpedia/collections/latest-core
- File `.ttl` (Turtle) hoặc `.nt` (N-Triples)
- Dùng `rdflib` để parse

```python
import rdflib

g = rdflib.Graph()
g.parse("persons.ttl", format="turtle")

triples = [(str(s), str(p), str(o)) for s, p, o in g]
```

### Kích thước mục tiêu

- ~3,000–10,000 thực thể (đủ để thấy sự khác biệt, không quá lớn)
- ~5–15 predicate phổ biến

---

## Bước 2: Tiền xử lý và tạo Feature Matrix

### Chuyển đổi triple RDF → vector

Mỗi thực thể (subject) được biểu diễn bởi một vector nhị phân:

- Chiều của vector = số predicate phổ biến
- Giá trị = 1 nếu thực thể có predicate đó, 0 nếu không

```python
import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer

# Tạo DataFrame từ triple
df = pd.DataFrame(triples, columns=['subject', 'predicate', 'object'])

# Lấy các predicate phổ biến (top 20)
top_predicates = df['predicate'].value_counts().head(20).index.tolist()
df_filtered = df[df['predicate'].isin(top_predicates)]

# Tạo feature matrix
grouped = df_filtered.groupby('subject')['predicate'].apply(list).reset_index()
mlb = MultiLabelBinarizer(classes=top_predicates)
feature_matrix = mlb.fit_transform(grouped['predicate'])

entities = grouped['subject'].tolist()
```

### Lưu ý

- Có thể dùng TF-IDF weighting thay vì binary nếu muốn phân biệt tần suất
- Cần giảm chiều (PCA) nếu vector quá thưa (sparse)

---

## Bước 3: Phân cụm

### K-Means

```python
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score
import matplotlib.pyplot as plt

# Tìm số cụm tối ưu bằng Elbow method
inertias = []
k_range = range(2, 15)
for k in k_range:
    km = KMeans(n_clusters=k, init='k-means++', n_init=10, random_state=42)
    km.fit(feature_matrix)
    inertias.append(km.inertia_)

plt.plot(k_range, inertias, 'bo-')
plt.xlabel('Số cụm k')
plt.ylabel('Inertia')
plt.title('Elbow Method')
plt.savefig('elbow.png')

# Chạy với k tối ưu (ví dụ k=5)
k_optimal = 5
kmeans = KMeans(n_clusters=k_optimal, init='k-means++', n_init=10, random_state=42)
kmeans_labels = kmeans.fit_predict(feature_matrix)

sil_km = silhouette_score(feature_matrix, kmeans_labels)
db_km = davies_bouldin_score(feature_matrix, kmeans_labels)
print(f"K-Means | Silhouette: {sil_km:.4f} | Davies-Bouldin: {db_km:.4f}")
```

### DBSCAN

```python
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import normalize

# Normalize trước khi dùng DBSCAN với cosine distance
X_norm = normalize(feature_matrix, norm='l2')

# Tìm eps phù hợp bằng k-distance graph
from sklearn.neighbors import NearestNeighbors
import numpy as np

nbrs = NearestNeighbors(n_neighbors=5).fit(X_norm)
distances, _ = nbrs.kneighbors(X_norm)
distances = np.sort(distances[:, -1])
plt.plot(distances)
plt.title('k-distance graph (chọn eps tại điểm gãy)')
plt.savefig('kdistance.png')

# Chạy DBSCAN
dbscan = DBSCAN(eps=0.3, min_samples=5, metric='cosine')
dbscan_labels = dbscan.fit_predict(X_norm)

# Lọc noise (-1) khi tính chỉ số
mask = dbscan_labels != -1
if mask.sum() > 1:
    sil_db = silhouette_score(X_norm[mask], dbscan_labels[mask])
    db_db = davies_bouldin_score(X_norm[mask], dbscan_labels[mask])
    n_noise = (dbscan_labels == -1).sum()
    print(f"DBSCAN  | Silhouette: {sil_db:.4f} | Davies-Bouldin: {db_db:.4f} | Noise: {n_noise}")
```

### Bảng so sánh kết quả phân cụm

| Thuật toán | Số cụm | Silhouette ↑ | Davies-Bouldin ↓ | Noise points |
| ---------- | ------ | ------------ | ---------------- | ------------ |
| K-Means    | k=5    | ?            | ?                | 0            |
| DBSCAN     | auto   | ?            | ?                | ?            |

_(điền sau khi chạy thực nghiệm)_

---

## Bước 4: Xây dựng Cluster Index (mô phỏng blockchain index)

```python
import json
import hashlib

def build_cluster_index(entities, labels):
    """
    Xây dựng chỉ mục: cluster_id → danh sách entity
    Mỗi cluster có hash để mô phỏng tính toàn vẹn blockchain
    """
    index = {}
    for entity, label in zip(entities, labels):
        label = int(label)
        if label not in index:
            index[label] = {"entities": [], "hash": ""}
        index[label]["entities"].append(entity)

    # Tính hash cho mỗi cluster (mô phỏng block hash)
    for cluster_id in index:
        content = str(sorted(index[cluster_id]["entities"])).encode()
        index[cluster_id]["hash"] = hashlib.sha256(content).hexdigest()

    return index

# Xây dựng index cho cả 2 thuật toán
index_kmeans = build_cluster_index(entities, kmeans_labels)
index_dbscan = build_cluster_index(entities, dbscan_labels)

# Lưu ra file
with open('index_kmeans.json', 'w') as f:
    json.dump(index_kmeans, f, indent=2)
```

---

## Bước 5: Thực nghiệm truy vấn

### Thiết kế truy vấn thử nghiệm

Cần thiết kế ít nhất **3 loại truy vấn**:

| Loại             | Ví dụ                                                           | Đặc điểm                    |
| ---------------- | --------------------------------------------------------------- | --------------------------- |
| Truy vấn đơn     | "Lấy tất cả entity có predicate birthPlace"                     | Đơn giản, kết quả rộng      |
| Truy vấn kết hợp | "Lấy entity có cả birthPlace VÀ occupation"                     | Trung bình                  |
| Truy vấn cụ thể  | "Lấy entity có nationality='Germany' và occupation='Scientist'" | Hẹp, test cluster hit ratio |

### Hàm đo thời gian

```python
import time

def query_without_clustering(df, predicate_filter):
    """Duyệt toàn bộ dữ liệu – baseline"""
    start = time.perf_counter()
    result = df[df['predicate'].isin(predicate_filter)]['subject'].unique()
    end = time.perf_counter()
    return result, end - start

def predict_cluster(query_predicates, kmeans_model, mlb):
    """Dự đoán cụm liên quan dựa trên predicate của truy vấn"""
    query_vec = mlb.transform([query_predicates])
    return kmeans_model.predict(query_vec)[0]

def query_with_clustering(df, predicate_filter, cluster_index, entities_in_cluster):
    """Chỉ duyệt trong cụm liên quan"""
    start = time.perf_counter()
    # Chỉ lọc các entity nằm trong cụm đã chọn
    result = df[
        (df['subject'].isin(entities_in_cluster)) &
        (df['predicate'].isin(predicate_filter))
    ]['subject'].unique()
    end = time.perf_counter()
    return result, end - start
```

### Chỉ số cần đo

| Chỉ số                | Ý nghĩa                                           |
| --------------------- | ------------------------------------------------- |
| **Query time (ms)**   | Thời gian trả về kết quả                          |
| **Speedup ratio**     | `time_no_cluster / time_with_cluster`             |
| **Cluster hit ratio** | Tỉ lệ kết quả nằm trong cụm được chọn (đo recall) |
| **Recall**            | Tỉ lệ kết quả đúng tìm được so với kết quả đầy đủ |

---

## Bước 6: Trực quan hóa và báo cáo

```python
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA

# Giảm xuống 2D để vẽ
pca = PCA(n_components=2)
X_2d = pca.fit_transform(feature_matrix)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# K-Means clusters
axes[0].scatter(X_2d[:, 0], X_2d[:, 1], c=kmeans_labels, cmap='tab10', s=5, alpha=0.6)
axes[0].set_title(f'K-Means (k={k_optimal})\nSilhouette={sil_km:.3f}')

# DBSCAN clusters
axes[1].scatter(X_2d[:, 0], X_2d[:, 1], c=dbscan_labels, cmap='tab10', s=5, alpha=0.6)
axes[1].set_title(f'DBSCAN\nSilhouette={sil_db:.3f}')

plt.tight_layout()
plt.savefig('cluster_visualization.png', dpi=150)
```

---

## Thư viện cần cài

```bash
pip install rdflib SPARQLWrapper scikit-learn pandas numpy matplotlib seaborn
```

---

## Cấu trúc file dự án gợi ý

```
bigdata_project/
├── data/
│   ├── raw/           # file .ttl hoặc .nt tải về
│   └── processed/     # DataFrame đã xử lý
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_preprocessing.ipynb
│   ├── 03_clustering.ipynb
│   └── 04_evaluation.ipynb
├── src/
│   ├── data_loader.py
│   ├── clustering.py
│   ├── query_engine.py
│   └── evaluation.py
├── results/
│   ├── index_kmeans.json
│   ├── index_dbscan.json
│   └── figures/
└── report/
```

---

## Checklist tiến độ

- [ ] Thu thập được bộ dữ liệu RDF (≥3000 thực thể)
- [ ] Tạo được feature matrix
- [ ] Chạy được K-Means, vẽ Elbow curve
- [ ] Chạy được DBSCAN, vẽ k-distance graph
- [ ] So sánh Silhouette Score và Davies-Bouldin của 2 thuật toán
- [ ] Xây dựng Cluster Index với hash (mô phỏng blockchain)
- [ ] Đo thời gian truy vấn có/không có clustering
- [ ] Vẽ PCA visualization 2D
- [ ] Viết báo cáo
