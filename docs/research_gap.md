# Research Gap và Hướng đi của Đồ án

> File này phân tích khoảng trống từ bài báo gốc BCLOD (2025)  
> và xác định chính xác những gì đồ án này sẽ làm.

---

## ⚠️ Phát hiện quan trọng: "Clustering" trong BCLOD ≠ ML Clustering

Đây là điểm dễ hiểu nhầm nhất và **quyết định hướng đi của toàn bộ đồ án**.

### BCLOD "cluster" CÁI GÌ?

|                         | BCLOD (bài báo gốc)                           | Đồ án này                                  |
| ----------------------- | --------------------------------------------- | ------------------------------------------ |
| **Đối tượng phân cụm**  | Node mạng (máy tính, server) theo vùng địa lý | Dữ liệu RDF triple theo nội dung/ngữ nghĩa |
| **Thuật toán**          | Raft consensus (bầu Leader)                   | K-Means, DBSCAN (học máy)                  |
| **Mục đích clustering** | Giảm bộ nhớ lưu trữ trên mỗi node             | Giảm không gian tìm kiếm khi truy vấn      |
| **"LOD property"**      | Chỉ là số hiệu cụm (Ci) trong block header    | Nhóm triple theo chủ đề ngữ nghĩa          |

### Hệ quả thực tế

Bài báo BCLOD **không** giải quyết bài toán truy vấn SPARQL hiệu quả trên nội dung dữ liệu. Đây chính là khoảng trống:

> Bài báo gốc tăng tốc truy vấn bằng cách biết dữ liệu nằm ở **cụm nào** (theo địa lý), nhưng **trong mỗi cụm** vẫn phải duyệt tuyến tính qua tất cả triple liên quan.

---

## Bảng phân tích 3 khoảng trống chính

### Gap 1: Không có ML clustering trên dữ liệu RDF

| Điều BCLOD làm                 | Điều BCLOD chưa làm                          |
| ------------------------------ | -------------------------------------------- |
| Phân cụm node mạng theo địa lý | Phân cụm RDF triple theo ngữ nghĩa/nội dung  |
| Biết dữ liệu ở cụm địa lý nào  | Biết dữ liệu thuộc chủ đề/nhóm ngữ nghĩa nào |
| Giảm số node phải liên lạc     | Giảm số triple phải duyệt trong một truy vấn |

**→ Đồ án giải quyết:** Áp dụng K-Means/DBSCAN lên vector đặc trưng của RDF triple để tạo các nhóm ngữ nghĩa, từ đó thu hẹp không gian tìm kiếm khi truy vấn.

---

### Gap 2: Không so sánh thuật toán phân cụm

Bài báo gốc chỉ mô tả việc phân cụm node theo địa lý (không dùng thuật toán ML), không có:

- So sánh nhiều thuật toán phân cụm
- Đánh giá chất lượng cụm (Silhouette Score, Davies-Bouldin)
- Phân tích ảnh hưởng của số cụm đến hiệu năng

**→ Đồ án giải quyết:** So sánh K-Means vs DBSCAN trên cùng bộ dữ liệu LOD, đánh giá bằng Silhouette Score và Davies-Bouldin Index.

---

### Gap 3: Không đánh giá tác động đến thời gian truy vấn nội dung

Bài báo đo: bandwidth, storage space, throughput – nhưng **không đo thời gian truy vấn** khi tìm kiếm triple theo nội dung (ví dụ: "lấy tất cả thực thể là Person có nationality=Vietnam").

**→ Đồ án giải quyết:** Đo thời gian truy vấn trong 2 kịch bản:

- Không phân cụm: duyệt toàn bộ dữ liệu
- Có phân cụm: chỉ duyệt trong cụm liên quan

---

## Phạm vi đồ án (Scope)

### Làm

- Lấy bộ dữ liệu RDF từ DBpedia/Wikidata (subset nhỏ)
- Chuyển triple RDF → vector số
- Áp dụng K-Means và DBSCAN → so sánh chất lượng cụm
- Xây dựng chỉ mục đơn giản mô phỏng cơ chế tra cứu cụm
- Đo thời gian truy vấn có/không có phân cụm

### Không làm (ngoài phạm vi)

- Xây dựng mạng blockchain thực sự (Ethereum, Hyperledger)
- Triển khai IPFS thực tế
- Xây dựng RBAC đầy đủ
- Phân cụm node mạng (đó là việc của BCLOD)

### Câu trả lời cho câu hỏi "đồ án làm gì khác bài báo?"

> Bài báo BCLOD phân cụm **node mạng** để lưu trữ hiệu quả hơn.  
> Đồ án này phân cụm **nội dung dữ liệu RDF** để truy vấn hiệu quả hơn.  
> Đây là hai tầng bổ sung cho nhau, không trùng lặp.

---

## Hướng giải thích cho giảng viên

Khi được hỏi "đồ án có gì mới so với bài báo gốc?":

1. **Khác đối tượng phân cụm:** BCLOD cluster node mạng; đồ án cluster dữ liệu RDF
2. **Bổ sung chỉ mục ngữ nghĩa:** Tạo thêm lớp index theo nội dung, không chỉ theo địa lý
3. **So sánh thuật toán:** Bài báo gốc không so sánh ML clustering; đồ án làm điều này
4. **Đo lường tác động truy vấn nội dung:** Bài báo không đo; đồ án có thực nghiệm định lượng
