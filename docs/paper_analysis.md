# Phân tích bài báo gốc: BCLOD (2025)

> **Nguồn:** Fateminasab, S. S., Bahrepour, D. & Kamel Tabbakh, S. R.  
> "A novel blockchain-based clustering model for linked open data storage and retrieval"  
> _Scientific Reports_, 15:5931, 2025. DOI: 10.1038/s41598-024-81915-9

---

## 1. Bài toán và động cơ

### 1.1 Vấn đề lưu trữ dữ liệu mở

Liên minh Châu Âu (GDPR) yêu cầu các tổ chức chia sẻ dữ liệu công khai. Tuy nhiên lưu trữ tập trung gặp 2 vấn đề lớn:

| Vấn đề                        | Giải thích                                    |
| ----------------------------- | --------------------------------------------- |
| **Single point of failure**   | Dữ liệu tập trung có thể bị thay đổi, mất mát |
| **Thiếu truy xuất nguồn gốc** | Không biết ai đã thêm/sửa dữ liệu gì, lúc nào |

→ Blockchain giải quyết được 2 điều này nhờ: **phân tán + bất biến + có thể kiểm tra**.

### 1.2 Vấn đề của Blockchain truyền thống

Tuy nhiên blockchain lại có vấn đề riêng:

| Vấn đề                                 | Giải thích                                                                        |
| -------------------------------------- | --------------------------------------------------------------------------------- |
| **Mất khả năng mở rộng (scalability)** | Càng nhiều block → càng ít node lưu đủ toàn bộ chuỗi → blockchain kém tin cậy hơn |
| **Truy xuất LOD chậm**                 | Thời gian truy vấn tuyến tính O(n) – phải duyệt qua tất cả block                  |
| **Riêng tư**                           | Dữ liệu mở nhưng một số thông tin cần bảo vệ quyền truy cập                       |

### 1.3 Linked Open Data (LOD) là gì?

LOD là dữ liệu mở được tổ chức theo chuẩn **RDF** (bộ ba: subject–predicate–object), có thể liên kết với nhau qua URI. Ví dụ:

```
<DBpedia:Vietnam> <hasCapital> <DBpedia:Hanoi>
<DBpedia:Hanoi>   <population> "8000000"
```

Đặc điểm quan trọng của LOD: dữ liệu **có liên kết** – truy vấn 1 thực thể có thể dẫn đến nhiều thực thể liên quan. Bài toán là làm sao truy vấn nhanh khi dữ liệu phân tán trên blockchain.

---

## 2. Giải pháp đề xuất: BCLOD

### 2.1 Ý tưởng cốt lõi

> **QUAN TRỌNG:** "Clustering" trong BCLOD **KHÔNG phải** thuật toán K-Means hay DBSCAN.  
> Đây là **phân vùng địa lý mạng lưới** – nhóm các _node mạng_ theo vùng/khu vực địa lý.  
> Mỗi cụm (cluster) = một nhóm máy tính trong cùng một vùng địa lý.

BCLOD gồm 3 bước chính:

```
Bước 1: Phân cụm node mạng + Tạo Linked Block
         ↓
Bước 2: Tổ chức lưu trữ với Partial Chain & Full Chain
         ↓
Bước 3: Kiểm soát truy cập 2 lớp (RBAC)
```

### 2.2 Bước 1 – Phân cụm node và Linked Block

- Các node mạng được chia thành các cụm C1, C2, C3, C4 (theo vùng địa lý)
- Trong mỗi cụm: chọn **1 Leader (Li)** + nhiều **Follower (F)** bằng thuật toán **Raft consensus**
- Transaction của user → gửi đến Leader → đóng gói vào **Linked Block**

**Cấu trúc Linked Block:**

```
┌─────────────────────────────┐
│ HEADER                      │
│   Ci (số hiệu cụm)  ← LOD  │
│   Timestamp                 │
│   Merkle root               │
│   Hash của block trước      │
├─────────────────────────────┤
│ BODY                        │
│   Merkle tree (transactions)│
└─────────────────────────────┘
```

> Trường **Ci** trong header chính là "tính chất LOD" – nó cho biết block này thuộc cụm nào, giúp truy vấn nhanh hơn bằng cách chỉ tìm trong đúng cụm.

### 2.3 Bước 2 – Partial Block, Partial Chain, Full Chain

**Vấn đề:** Nếu mỗi node phải lưu TẤT CẢ linked block → tốn quá nhiều bộ nhớ.

**Giải pháp:** Tạo **Partial Block** = phiên bản nhỏ của Linked Block:

```
┌─────────────────────────────┐
│ HEADER (254 bytes)          │
│   Ci, Timestamp, Merkle,    │
│   Hash của block trước      │
├─────────────────────────────┤
│ BODY (32 bytes)             │
│   Hash của body Linked Block│
└─────────────────────────────┘
Tổng: 286 bytes (thay vì 67,070 bytes)
```

**Hai loại chuỗi:**

| Loại                    | Lưu ở đâu           | Chứa gì                                                 |
| ----------------------- | ------------------- | ------------------------------------------------------- |
| **Partial Chain (PCi)** | Mỗi cụm Ci          | Linked block của chính cụm + Partial block của cụm khác |
| **Full Chain (FCi)**    | Cross-region server | CHỈ partial block từ tất cả cụm                         |

**Hai loại IPFS:**

| Loại                         | Lưu ở đâu           | Chứa gì                               |
| ---------------------------- | ------------------- | ------------------------------------- |
| **IPFS-Ci** (local)          | Mỗi cụm             | Raw data của transaction trong cụm đó |
| **IPFS-R** (global/regional) | Cross-region server | Hash transaction + số cụm tương ứng   |

### 2.4 Bước 3 – Two-layer RBAC

**Layer 1 (intra-cluster):** Xác thực user, gán cấp độ truy cập:

- **Unlimited access:** xem được raw data
- **Limited access:** chỉ xác minh tính toàn vẹn (không xem được nội dung)

**Layer 2 (cross-cluster):** Smart contract liên lạc giữa các cụm qua cross-region server khi user yêu cầu dữ liệu không nằm trong cụm của họ.

---

## 3. Luồng hoạt động

### 3.1 Lưu dữ liệu

```
User → gửi transaction đến Leader (Li)
     → Li đóng gói vào Linked Block
     → Follower nodes xác minh bằng Raft
     → Khi có time frame: Li thêm LB vào PC của cụm mình
     → Raw data → IPFS-Ci (local)
     → Tạo Partial Block → gửi đến cụm khác + cross-region
     → Hash transaction + cluster number → IPFS-R
```

### 3.2 Truy vấn dữ liệu

```
User (cụm i) yêu cầu dữ liệu X
    → Tìm trong PC của cụm i
    → Nếu có: trả về theo access level
    → Nếu không có: hỏi cross-region server
        → cross-region tra IPFS-R → lấy cluster number của X
        → gửi request đến cụm j (nơi X được tạo)
        → cụm j lấy raw data từ IPFS-Cj → trả về
        → cross-region → cụm i → user
```

---

## 4. Kết quả thực nghiệm

**Dataset:** COVID-19 death rate từ WHO, chia thành 4 cụm:

- Asia, Africa, America, Australia+Europe

**Kết quả so sánh:**

### Bandwidth (bytes per block transmission)

| Model      | Bytes   | So sánh           |
| ---------- | ------- | ----------------- |
| Trad-Chain | 825,098 | 1x (baseline)     |
| CID-Chain  | 300     | 2,750x ít hơn     |
| **BCLOD**  | **286** | **2,884x ít hơn** |

### Storage space (4 blocks, 4 clusters)

| Model      | Bytes      | So sánh         |
| ---------- | ---------- | --------------- |
| Trad-Chain | 3,300,392  | 1x              |
| CID-Chain  | 1,200      | 2,753x ít hơn   |
| **BCLOD**  | **67,928** | **~48x ít hơn** |

### Global IPFS storage

| Model     | Global IPFS (Bytes)         |
| --------- | --------------------------- |
| CID-Chain | 19,646,632                  |
| **BCLOD** | **133,632** _(147x ít hơn)_ |

**Throughput:** BCLOD = 1,044 × n (với n = số cụm) – tăng tuyến tính theo số cụm.

---

## 5. Bảo mật

| Tấn công    | BCLOD | Cách phòng                                                                 |
| ----------- | ----- | -------------------------------------------------------------------------- |
| **Fork**    | ✓     | FIFO queue cấp time frame, mỗi cụm chỉ broadcast trong time frame của mình |
| **DDoS**    | ✓     | RBAC 2 lớp kiểm soát quyền tất cả role                                     |
| **Eclipse** | ✓     | Chỉ follower đã xác thực trong cụm mới được verify block                   |
| **Sybil**   | ✓     | Mỗi follower được gán vote score, không thể tham gia nhiều lần             |

---

## 6. Hạn chế và hướng tương lai (của bài báo)

Tác giả tự nhận trong phần Conclusion:

1. **Clustering chưa tối ưu:** "we plan to enhance the clustering approach by considering additional features of the network nodes" → Hiện tại chỉ phân cụm theo địa lý, chưa dùng thêm đặc trưng nào khác
2. **LOD property còn giới hạn:** Limited-level users chưa truy xuất được nhiều data qua LOD property
3. **Chưa áp dụng cho healthcare LOD:** Vẫn chỉ là hướng tương lai

---

## 7. Môi trường thực nghiệm

- Python 3.9.5
- Windows 10, 64-bit
- RAM: 10 GB
- CPU: Intel Core i5
- Có dùng thêm virtual machines

---

## 8. Tóm tắt một câu

> BCLOD phân cụm các **node mạng** theo địa lý, dùng cấu trúc block đặc biệt (linked + partial) để giảm dung lượng lưu trữ trên mỗi node, và dùng số hiệu cụm (Ci) làm chỉ mục LOD để tăng tốc truy vấn – thay vì duyệt tuyến tính toàn chuỗi.
