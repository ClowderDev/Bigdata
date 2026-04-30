# Hướng dẫn cài đặt và chạy Project (Windows)

> **Đề tài:** Tiếp cận lai nhằm cải thiện truy vấn Linked Open Data dựa trên Blockchain kết hợp phân cụm học máy  
> **Môi trường đã kiểm thử:** Windows 10/11, Python 3.11–3.14, PySpark 4.1, scikit-learn 1.8

---

## Yêu cầu hệ thống

| Thành phần      | Phiên bản tối thiểu | Ghi chú                                     |
| --------------- | ------------------- | ------------------------------------------- |
| Windows         | 10 64-bit           | Windows 11 cũng được                        |
| Python          | 3.11+               | Khuyến nghị 3.11 hoặc 3.14                  |
| RAM             | 4 GB                | 8 GB nếu chạy step 6 (100K entities)        |
| Dung lượng disk | ~500 MB             | Bao gồm thư viện Python và dữ liệu sinh ra  |
| Java JDK        | 11+                 | **Chỉ cần cho Step 5 (PySpark)**            |
| Internet        | Tùy chọn            | Chỉ cần khi cài thư viện lần đầu và step 1b |

---

## Bước 1: Cài Python

1. Vào **https://www.python.org/downloads/** → tải **Python 3.11.x** hoặc **3.14.x** (Windows installer 64-bit)
2. Chạy file `.exe` vừa tải
3. **QUAN TRỌNG:** Tích vào ô **"Add python.exe to PATH"** trước khi nhấn Install Now
4. Nhấn **Install Now** → chờ xong → Close

**Kiểm tra cài thành công:**

Mở PowerShell (`Windows + R` → gõ `powershell` → Enter):

```powershell
python --version
# Phải thấy: Python 3.11.x  hoặc  Python 3.14.x
```

---

## Bước 2: Cài Java JDK (chỉ cần cho PySpark — Step 5)

1. Vào **https://adoptium.net/** → tải **Eclipse Temurin JDK 11** (Windows x64 Installer)
2. Chạy installer, giữ mặc định, hoàn tất
3. Khởi động lại PowerShell

**Kiểm tra:**

```powershell
java -version
# Phải thấy: openjdk version "11.x.x" ...
```

> Nếu không cài Java, Step 5 sẽ lỗi. Các bước 1–4 và 6 vẫn chạy bình thường không cần Java.

---

## Bước 3: Tải source code

Mở PowerShell và chạy:

```powershell
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

> Nếu chưa cài Git: tải tại **https://git-scm.com/download/win**, cài mặc định.

---

## Bước 4: Cài các thư viện Python

```powershell
pip install -r requirements.txt
```

Chờ cài xong (khoảng 3–10 phút tùy tốc độ mạng). Các thư viện được cài:

| Thư viện     | Phiên bản | Dùng cho                 |
| ------------ | --------- | ------------------------ |
| scikit-learn | ≥ 1.3     | K-Means, DBSCAN, metrics |
| pandas       | ≥ 2.0     | Xử lý dữ liệu dạng bảng  |
| numpy        | ≥ 1.24    | Ma trận đặc trưng        |
| matplotlib   | ≥ 3.7     | Vẽ biểu đồ               |
| seaborn      | ≥ 0.12    | Biểu đồ nâng cao         |
| pyspark      | ≥ 4.1     | So sánh với MLlib        |
| requests     | ≥ 2.28    | Fetch dữ liệu Wikidata   |

---

## Bước 5: Cài winutils cho PySpark trên Windows (bắt buộc cho Step 5)

PySpark trên Windows cần `winutils.exe` để đọc file hệ thống cục bộ. Chạy lệnh sau trong PowerShell **với quyền Administrator**:

```powershell
# Tạo thư mục
New-Item -ItemType Directory -Force -Path "C:\hadoop\bin"

# Tải winutils.exe
Invoke-WebRequest `
  -Uri "https://github.com/cdarlint/winutils/raw/master/hadoop-3.3.5/bin/winutils.exe" `
  -OutFile "C:\hadoop\bin\winutils.exe"

# Tải hadoop.dll
Invoke-WebRequest `
  -Uri "https://github.com/cdarlint/winutils/raw/master/hadoop-3.3.5/bin/hadoop.dll" `
  -OutFile "C:\hadoop\bin\hadoop.dll"
```

**Kiểm tra:**

```powershell
Test-Path "C:\hadoop\bin\winutils.exe"   # Phải trả về True
Test-Path "C:\hadoop\bin\hadoop.dll"     # Phải trả về True
```

> `HADOOP_HOME` được set tự động trong `src/step5_spark_kmeans.py`. Không cần cài Hadoop đầy đủ.

---

## Bước 6: Chạy project

### Cách 1 — Chạy toàn bộ pipeline tự động (khuyến nghị)

```powershell
.\run_all.ps1
```

Pipeline chạy lần lượt 6 bước, mỗi bước in kết quả ra màn hình.  
Tổng thời gian: **khoảng 3–5 phút** (chủ yếu do Step 5 khởi động JVM ~15 giây và Step 6 sinh 680K triples).

### Cách 2 — Chạy từng bước thủ công

```powershell
# Step 1: Sinh 5000 entity RDF giả lập (offline, ~1 giây)
python src\step1_generate_data.py

# [Tùy chọn] Step 1b: Tải dữ liệu thực từ Wikidata (cần internet, ~2–5 phút)
# Kết quả ghi đè data/rdf_triples.csv, các bước sau dùng dữ liệu thực
python src\step1b_fetch_dbpedia.py

# Step 2: RDF triples → feature matrix nhị phân (entity × predicate)
python src\step2_preprocess.py

# Step 3: K-Means (k=5, k-means++) + DBSCAN, tính Silhouette, DBI, vẽ biểu đồ
python src\step3_clustering.py

# Step 4: Thực nghiệm 6 truy vấn Q1–Q6, đo speedup và recall, tính CHR
python src\step4_evaluation.py

# Step 5: So sánh PySpark MLlib KMeans vs Scikit-learn (cần winutils)
python src\step5_spark_kmeans.py

# Step 6: Thực nghiệm scalability 5K → 100K entities
python src\step6_scalability.py
```

---

## Bước 7: Xem kết quả

Toàn bộ output nằm trong thư mục `results/`:

| File                            | Nội dung                          | Sinh bởi |
| ------------------------------- | --------------------------------- | -------- |
| `elbow_curve.png`               | Elbow curve chọn k tối ưu         | Step 3   |
| `kdistance.png`                 | K-distance plot chọn eps DBSCAN   | Step 3   |
| `cluster_viz.png`               | Trực quan hóa cụm (PCA 2D)        | Step 3   |
| `clustering_comparison.txt`     | So sánh K-Means vs DBSCAN         | Step 3   |
| `query_time_comparison.png`     | Biểu đồ thời gian truy vấn        | Step 4   |
| `speedup_chart.png`             | Speedup ratio Q1–Q6               | Step 4   |
| `evaluation_report.txt`         | Bảng đầy đủ Speedup, Recall, CHR  | Step 4   |
| `spark_vs_sklearn_clusters.png` | So sánh phân cụm sklearn vs Spark | Step 5   |
| `spark_vs_sklearn_bars.png`     | Bar chart thời gian fit           | Step 5   |
| `spark_comparison.txt`          | Bảng chi tiết sklearn vs PySpark  | Step 5   |
| `scalability_speedup.png`       | Speedup theo kích thước dataset   | Step 6   |
| `scalability_time.png`          | Thời gian query theo dataset size | Step 6   |
| `scalability_table.txt`         | Bảng scalability đầy đủ           | Step 6   |

---

## Xử lý lỗi thường gặp

### Lỗi 1: `UnicodeEncodeError: 'charmap' codec...`

```
UnicodeEncodeError: 'charmap' codec can't encode character '\u1ea1'
```

**Nguyên nhân:** PowerShell dùng encoding cp1252, không encode được tiếng Việt.  
**Giải pháp:** Dùng lệnh sau thay vì `.\run_all.ps1`:

```powershell
$env:PYTHONIOENCODING = "utf-8"
.\run_all.ps1
```

> `run_all.ps1` đã tự set biến này — lỗi chỉ xảy ra nếu gọi `python src\stepX.py` trực tiếp.

---

### Lỗi 2: PySpark lỗi `FAILED_TO_GET_NEXT_ROW` hoặc đọc 0 rows

**Nguyên nhân:** Thiếu `winutils.exe` hoặc `hadoop.dll` trong `C:\hadoop\bin`.  
**Giải pháp:** Thực hiện lại Bước 5.

---

### Lỗi 3: `ModuleNotFoundError: No module named 'pyspark'`

**Giải pháp:**

```powershell
pip install pyspark>=4.1.0
```

---

### Lỗi 4: `java.lang.IllegalStateException` khi chạy PySpark

**Nguyên nhân:** Java chưa được cài hoặc version < 11.  
**Giải pháp:** Cài Eclipse Temurin JDK 11 (Bước 2), khởi động lại PowerShell.

---

## Cấu trúc thư mục đầy đủ

```
Bigdata/
├── docs/
│   ├── thuyet_minh_de_tai.md     ← Thuyết minh đề tài NCKH
│   ├── paper.pdf                 ← Bài báo gốc BCLOD (Scientific Reports 2025)
│   ├── paper_analysis.md         ← Phân tích bài báo gốc
│   ├── research_gap.md           ← Phân tích khoảng trống nghiên cứu
│   ├── implementation_guide.md   ← Roadmap thực hiện
│   ├── run_setup_guide.md        ← File này
│   └── detai.md                  ← Tên đề tài tham chiếu
│
├── src/
│   ├── step1_generate_data.py    ← Sinh dữ liệu RDF synthetic (5000 entity, 5 nhóm)
│   ├── step1b_fetch_dbpedia.py   ← [Tùy chọn] Tải dữ liệu thực Wikidata SPARQL
│   ├── step2_preprocess.py       ← RDF → binary feature matrix (entity × predicate)
│   ├── step3_clustering.py       ← K-Means + DBSCAN, Silhouette, DBI, Cluster Index
│   ├── step4_evaluation.py       ← Truy vấn Q1–Q6, đo Speedup, Recall, CHR
│   ├── step5_spark_kmeans.py     ← PySpark MLlib KMeans vs scikit-learn, ARI
│   └── step6_scalability.py      ← Scalability experiment 5K → 100K entities
│
├── data/                         ← Sinh tự động khi chạy pipeline
│   ├── rdf_triples.csv           ← Step 1/1b output
│   ├── feature_matrix.npy        ← Step 2 output
│   ├── entities.json             ← Step 2 output
│   ├── predicates.json           ← Step 2 output
│   ├── true_labels.json          ← Step 2 output
│   ├── clustering_results.csv    ← Step 3 output
│   ├── cluster_index_kmeans.json ← Step 3 output (SHA-256 hash per cluster)
│   ├── cluster_index_dbscan.json ← Step 3 output
│   ├── cluster_index_spark.json  ← Step 5 output
│   └── dbpedia_raw.json          ← Step 1b cache (tránh re-fetch)
│
├── results/                      ← Sinh tự động khi chạy pipeline
│   ├── *.png                     ← Biểu đồ (13 file)
│   └── *.txt / *.csv             ← Báo cáo văn bản (4 file)
│
├── requirements.txt              ← Danh sách thư viện Python
├── run_all.ps1                   ← Script chạy toàn bộ pipeline
└── README.md                     ← Tổng quan project
```
