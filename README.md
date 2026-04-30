# A Hybrid Approach for Improving Blockchain-based Linked Open Data Retrieval Using Machine Learning Clustering

> **TIẾP CẬN LAI NHẰM CẢI THIỆN TRUY VẤN LINKED OPEN DATA DỰA TRÊN BLOCKCHAIN KẾT HỢP PHÂN CỤM HỌC MÁY**  
> Đề tài Nghiên cứu Khoa học Sinh viên — ĐH Công nghệ Thông tin, ĐHQG TP.HCM, 2025

---

## Tổng quan

Project này triển khai và thực nghiệm một hướng tiếp cận lai: kết hợp **phân cụm học máy** (K-Means, DBSCAN) với kiến trúc **Blockchain-based Clustered LOD (BCLOD)** để cải thiện tốc độ truy vấn Linked Open Data (LOD).

**Bài báo gốc tham chiếu:**  
Fateminasab et al., _"A novel blockchain-based clustering model for linked open data storage and retrieval"_, Scientific Reports 15:5931, 2025. ([docs/paper.pdf](docs/paper.pdf))

**Đóng góp chính:**

- Thay thế phân cụm theo địa lý (node mạng) của BCLOD bằng **phân cụm ngữ nghĩa** trên nội dung RDF triple
- Xây dựng Cluster Index (SHA-256 hash/cụm) để hướng query đến đúng partition, giảm 80% I/O
- So sánh K-Means vs DBSCAN trên 6 loại truy vấn (Q1–Q6) với các chỉ số: Speedup, Recall, Cluster Hit Ratio (CHR)
- So sánh scikit-learn vs PySpark MLlib (ARI = 1.000)
- Thực nghiệm scalability 5K → 100K entities

---

## Kiến trúc pipeline

```
[Dữ liệu RDF]         step1_generate_data.py  (synthetic)
      hoặc             step1b_fetch_dbpedia.py (Wikidata thực)
        ↓
[Feature Matrix]       step2_preprocess.py     (entity × predicate binary)
        ↓
[Cluster Index]        step3_clustering.py     (K-Means k=5, DBSCAN cosine)
        ↓
[Query Experiment]     step4_evaluation.py     (Q1–Q6, Speedup, Recall, CHR)
        ↓
[Spark Comparison]     step5_spark_kmeans.py   (PySpark MLlib vs sklearn)
        ↓
[Scalability]          step6_scalability.py    (5K–100K entities)
```

---

## Kết quả thực nghiệm

### Phân cụm (Step 3 — 5000 entities, 25 features)

| Thuật toán        | Số cụm | Silhouette ↑ | Davies-Bouldin ↓ |
| ----------------- | ------ | ------------ | ---------------- |
| K-Means (k=5)     | 5      | **0.6089**   | 0.6598           |
| DBSCAN (eps=0.05) | 56     | 1.0\*        | 0.0\*            |

\*DBSCAN tạo nhiều micro-cluster — Silhouette/DBI không phản ánh đúng chất lượng thực tế.

### Truy vấn LOD (Step 4 — 6 queries Q1–Q6)

| Phương pháp             | Avg Speedup | Avg Recall | Avg CHR   |
| ----------------------- | ----------- | ---------- | --------- |
| Baseline (scan toàn bộ) | 1.00x       | 1.000      | 1.000     |
| K-Means                 | ~0.95x      | **0.945**  | **0.333** |
| DBSCAN                  | ~1.08x      | 0.862      | 0.312     |

> CHR = 0.333 có nghĩa K-Means chỉ tìm trong 1–2/5 clusters mỗi query.

### Scalability (Step 6 — BCLOD-style partitioned storage)

| Dataset       | Baseline | K-Means | Speedup   | Scan% |
| ------------- | -------- | ------- | --------- | ----- |
| 5K entities   | 42ms     | 33ms    | 1.28x     | 21%   |
| 10K entities  | 91ms     | 87ms    | 1.04x     | 21%   |
| 25K entities  | 182ms    | 186ms   | ~1.00x    | 21%   |
| 50K entities  | 409ms    | 403ms   | 1.02x     | 21%   |
| 100K entities | 813ms    | 791ms   | **1.03x** | 21%   |

Scan% = 21% trên mọi kích thước → Cluster Index tiết kiệm **~80% I/O** nhất quán.

### PySpark vs Scikit-learn (Step 5)

| Chỉ số               | Scikit-learn | PySpark MLlib |
| -------------------- | ------------ | ------------- |
| Thời gian fit        | ~2,200ms     | ~11,000ms     |
| Silhouette Score     | 0.6089       | 0.8223        |
| ARI (nhất quán nhãn) | **1.0000**   | —             |

PySpark chậm hơn trên dataset nhỏ (JVM overhead), nhưng cần thiết để scale lên dataset LOD thực tế (DBpedia: 4.58B triple).

---

## Cài đặt nhanh

```powershell
# 1. Clone repo
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

# 2. Cài thư viện
pip install -r requirements.txt

# 2. Cài winutils cho PySpark (chạy PowerShell với quyền Admin)
New-Item -ItemType Directory -Force -Path "C:\hadoop\bin"
Invoke-WebRequest -Uri "https://github.com/cdarlint/winutils/raw/master/hadoop-3.3.5/bin/winutils.exe" -OutFile "C:\hadoop\bin\winutils.exe"
Invoke-WebRequest -Uri "https://github.com/cdarlint/winutils/raw/master/hadoop-3.3.5/bin/hadoop.dll"   -OutFile "C:\hadoop\bin\hadoop.dll"

# 3. Chạy toàn bộ pipeline
.\run_all.ps1
```

> Xem hướng dẫn chi tiết tại [docs/run_setup_guide.md](docs/run_setup_guide.md)

---

## Cấu trúc thư mục

```
Bigdata/
├── docs/                          ← Tài liệu học thuật
│   ├── thuyet_minh_de_tai.md      ← Thuyết minh đề tài
│   ├── paper.pdf                  ← Bài báo BCLOD gốc
│   ├── paper_analysis.md          ← Phân tích bài báo
│   ├── research_gap.md            ← Khoảng trống nghiên cứu
│   ├── implementation_guide.md    ← Roadmap thực hiện
│   └── run_setup_guide.md         ← Hướng dẫn cài đặt chi tiết
│
├── src/                           ← Source code (7 script)
│   ├── step1_generate_data.py     ← Dữ liệu RDF synthetic
│   ├── step1b_fetch_dbpedia.py    ← [Optional] Wikidata SPARQL
│   ├── step2_preprocess.py        ← RDF → feature matrix
│   ├── step3_clustering.py        ← K-Means + DBSCAN
│   ├── step4_evaluation.py        ← Truy vấn + metrics
│   ├── step5_spark_kmeans.py      ← PySpark vs sklearn
│   └── step6_scalability.py       ← Scalability experiment
│
├── data/                          ← Sinh tự động
├── results/                       ← Sinh tự động (biểu đồ + báo cáo)
├── requirements.txt
├── run_all.ps1                    ← Chạy toàn bộ pipeline
└── README.md                      ← File này
```

---

## Chi tiết từng bước

### Step 1 — Sinh dữ liệu RDF (`step1_generate_data.py`)

- Sinh **5000 entity** kiểu DBpedia Person, phân bố đều 5 nhóm ngữ nghĩa
- Mỗi nhóm có bộ predicate đặc trưng: Scientist, Athlete, Politician, Artist, Businessman
- Output: `data/rdf_triples.csv` (~37,500 triples)

### Step 1b — Dữ liệu thực Wikidata (`step1b_fetch_dbpedia.py`) [Tùy chọn]

- Fetch từ Wikidata SPARQL endpoint (https://query.wikidata.org/sparql)
- 483 entities thực tế, 5 nhóm, cache tại `data/dbpedia_raw.json`
- Ghi đè `data/rdf_triples.csv` để các bước sau dùng dữ liệu thực

### Step 2 — Tiền xử lý (`step2_preprocess.py`)

- Chuyển RDF triples → ma trận nhị phân **5000 × 25** (entity × predicate)
- Lọc 25 predicate xuất hiện nhiều nhất, tính mật độ

### Step 3 — Phân cụm (`step3_clustering.py`)

- **K-Means**: k-means++, Elbow method tự động chọn k, Silhouette + DBI
- **DBSCAN**: cosine distance, k-distance plot tự động gợi ý eps
- Xây dựng **Cluster Index**: `{cluster_id: {entities: [...], hash: "sha256..."} }`
- Hash SHA-256 mô phỏng cơ chế toàn vẹn dữ liệu của blockchain

### Step 4 — Thực nghiệm truy vấn (`step4_evaluation.py`)

- 6 truy vấn Q1–Q6: từ đơn giản (1 predicate) đến kết hợp (3 predicate)
- Mỗi query chạy 20 lần, lấy trung bình
- Chỉ số: **Speedup**, **Recall**, **CHR** (Cluster Hit Ratio)
- DBSCAN dùng chiến lược top-N clusters (85% coverage)

### Step 5 — So sánh PySpark (`step5_spark_kmeans.py`)

- Fit K-Means trên PySpark MLlib (local mode) vs scikit-learn
- Tính ARI để đo độ nhất quán nhãn giữa 2 thư viện
- Giải thích khi nào cần PySpark (dataset LOD thực tế hàng tỷ triple)

### Step 6 — Scalability (`step6_scalability.py`)

- Sinh và test trên 5 kích thước: 5K / 10K / 25K / 50K / 100K entities
- Mô phỏng **BCLOD-style pre-partitioned storage**: mỗi cluster là partition riêng
- Đo Speedup, Recall, CHR, Scan% tại mỗi kích thước

---

## Yêu cầu hệ thống

- **OS:** Windows 10/11 64-bit
- **Python:** 3.11+ (đã kiểm thử trên 3.14.0)
- **Java JDK:** 11+ (Eclipse Temurin, chỉ cần cho Step 5)
- **RAM:** ≥ 4 GB (khuyến nghị 8 GB cho Step 6)
- **winutils:** `C:\hadoop\bin\winutils.exe` + `hadoop.dll` (chỉ cần cho Step 5)
