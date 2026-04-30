# ĐẠI HỌC QUỐC GIA TP. HCM

# TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN

---

# THUYẾT MINH ĐỀ TÀI NGHIÊN CỨU KHOA HỌC SINH VIÊN 2025

---

## A. THÔNG TIN CHUNG

### A1. Tên đề tài

**Tên tiếng Việt (IN HOA):**
TIẾP CẬN LAI NHẰM CẢI THIỆN TRUY VẤN LINKED OPEN DATA DỰA TRÊN BLOCKCHAIN KẾT HỢP PHÂN CỤM HỌC MÁY

**Tên tiếng Anh (IN HOA):**
A HYBRID APPROACH FOR IMPROVING BLOCKCHAIN-BASED LINKED OPEN DATA RETRIEVAL USING MACHINE LEARNING CLUSTERING

---

### A2. Thời gian thực hiện

02 tháng (kể từ khi được duyệt)

---

### A3. Tổng kinh phí

Không sử dụng kinh phí

---

### A4. Chủ nhiệm

- Họ và tên: _(điền thông tin)_
- Ngày, tháng, năm sinh: _(điền thông tin)_ – Giới tính (Nam/Nữ): _(điền thông tin)_
- Số CCCD: _(điền thông tin)_ ; Ngày cấp: _(điền thông tin)_ ; Nơi cấp: _(điền thông tin)_
- Mã số sinh viên: _(điền thông tin)_
- Số điện thoại liên lạc: _(điền thông tin)_
- Đơn vị (Khoa): _(điền thông tin)_

---

### A5. Thành viên đề tài

| TT  | Họ tên | MSSV | Khoa |
| --- | ------ | ---- | ---- |
| 1   |        |      |      |
| 2   |        |      |      |

---

## B. MÔ TẢ NGHIÊN CỨU

### B1. Giới thiệu về đề tài

Trong thập kỷ gần đây, lượng dữ liệu được công bố công khai trên Internet tăng trưởng với tốc độ chưa từng có. Đặc biệt, phong trào **dữ liệu mở liên kết** (Linked Open Data – LOD) đã tạo ra một kho tri thức khổng lồ mang tính toàn cầu: chỉ riêng DBpedia đã chứa hơn 4,58 tỷ bộ ba dữ liệu (triple), Wikidata vượt 100 triệu mục thông tin, và con số này vẫn tiếp tục tăng mỗi ngày [1]. LOD tổ chức thông tin theo chuẩn RDF (Resource Description Framework) dưới dạng đồ thị tri thức, cho phép biểu diễn thực thể và quan hệ giữa chúng một cách thống nhất, có thể truy vấn thông qua ngôn ngữ SPARQL. Nhờ những đặc điểm đó, LOD đã được ứng dụng rộng rãi trong các hệ thống hỏi đáp ngôn ngữ tự nhiên, đặt lịch y tế, phân tích học thuật và trợ lý ảo thông minh.

Tuy vậy, khi quy mô đồ thị RDF ngày càng lớn và phân tán trên nhiều máy chủ, **hiệu năng truy vấn SPARQL trở thành nút thắt nghiêm trọng**. Một truy vấn đơn giản phải duyệt hàng triệu triple không liên quan trước khi trả về kết quả, gây độ trễ cao và tiêu tốn tài nguyên tính toán đáng kể [2]. Song song đó, LOD còn đối mặt với vấn đề **xác thực nguồn gốc dữ liệu** (data provenance): thông tin được đóng góp từ nhiều nguồn khác nhau, không có cơ chế kiểm chứng ai đã thêm triple nào và vào thời điểm nào, dẫn đến nguy cơ dữ liệu sai lệch hoặc bị giả mạo – điều đặc biệt nghiêm trọng trong các lĩnh vực y tế, pháp luật hay tài chính.

Để giải quyết vấn đề toàn vẹn và minh bạch dữ liệu, công nghệ **chuỗi khối** (blockchain) đang được nhiều nhóm tác giả đề xuất tích hợp vào các hệ thống LOD. Với đặc tính phi tập trung, bất biến và có thể kiểm tra công khai, blockchain cung cấp một lớp bảo đảm tin cậy mà các cơ sở dữ liệu truyền thống khó đạt được [3]. Tuy nhiên, thách thức lớn đặt ra là: blockchain không được thiết kế để lưu trữ trực tiếp khối lượng dữ liệu LOD khổng lồ, và chi phí giao dịch trên mạng blockchain thực tế rất cao nếu lưu từng triple riêng lẻ.

Tiêu biểu cho hướng tiếp cận kết hợp này là bài báo _"A novel blockchain-based clustering model for linked open data storage and retrieval"_ (Scientific Reports, 2025) [4]. Tác giả đề xuất mô hình sử dụng kỹ thuật phân cụm để nhóm các triple RDF có ngữ nghĩa tương đồng thành các cụm, lưu siêu dữ liệu (metadata) của từng cụm lên blockchain để đảm bảo toàn vẹn, trong khi dữ liệu thực được lưu ngoài chuỗi (off-chain). Hướng tiếp cận này có ý nghĩa thực tiễn rõ ràng: thay vì tìm kiếm trên toàn bộ đồ thị, hệ thống chỉ cần xác định cụm liên quan rồi thực hiện truy vấn cục bộ trong cụm đó, giảm thiểu đáng kể không gian tìm kiếm.

Qua phân tích bài báo gốc cùng một số công trình liên quan, đề tài nhận thấy một số **khoảng trống** đáng được tìm hiểu thêm trong phạm vi đồ án môn học:

- Bài báo gốc đề xuất và sử dụng một thuật toán phân cụm cụ thể, nhưng **chưa có sự so sánh hệ thống** giữa nhiều phương pháp phân cụm khác nhau trên cùng bộ dữ liệu LOD, để xác định thuật toán nào phù hợp nhất với đặc thù dữ liệu đồ thị RDF.
- Các **chỉ số đánh giá chất lượng phân cụm** (ví dụ: Silhouette Score, Davies-Bouldin Index) chưa được phân tích đầy đủ, gây khó khăn cho việc so sánh khách quan giữa các mô hình.
- Ảnh hưởng của **số lượng cụm** đến thời gian truy vấn chưa được đo đạc định lượng một cách hệ thống, thiếu cơ sở để lựa chọn tham số tối ưu trong thực tiễn.

Xuất phát từ những khoảng trống đó, đề tài hướng đến việc **xây dựng và thực nghiệm một mô hình lai**, trong đó áp dụng và so sánh một số thuật toán phân cụm học máy phổ biến (tiêu biểu là K-Means và DBSCAN) trên một bộ dữ liệu LOD lấy từ nguồn công khai, kết hợp cơ chế lưu trữ lấy cảm hứng từ blockchain, và đánh giá định lượng tác động của phân cụm đến hiệu năng truy vấn. Phạm vi đề tài được giới hạn ở mức đồ án môn học, ưu tiên tính khả thi và khả năng đo lường kết quả cụ thể.

---

### B2. Mục tiêu, nội dung, kế hoạch thực hiện

#### B2.1. Mục tiêu

Đề tài đặt ra các mục tiêu cụ thể như sau:

- Tìm hiểu được các khái niệm nền tảng về dữ liệu mở liên kết (LOD), chuẩn biểu diễn dữ liệu RDF, ngôn ngữ truy vấn SPARQL, một số kỹ thuật phân cụm học máy phổ biến (K-Means, DBSCAN hoặc các thuật toán tương đương) và cơ chế lưu trữ off-chain kết hợp blockchain áp dụng cho LOD.

- Thu thập và tiền xử lý thành công một bộ dữ liệu LOD từ nguồn công khai (DBpedia hoặc Wikidata), chuyển đổi về dạng biểu diễn số phù hợp cho việc phân cụm.

- Xây dựng và so sánh ít nhất hai thuật toán phân cụm trên bộ dữ liệu đã chuẩn bị, đánh giá qua các chỉ số định lượng như Silhouette Score và thời gian thực thi.

- Thiết kế được một mô hình lưu trữ lai đơn giản (lưu trữ ngoài chuỗi có chỉ mục toàn vẹn mô phỏng blockchain), từ đó đánh giá tác động của phân cụm đến tốc độ truy vấn so với phương pháp không phân cụm.

- Tổng hợp kết quả, so sánh với hướng tiếp cận trong bài báo gốc [4] và rút ra nhận xét về tính phù hợp của từng phương pháp phân cụm trong bài toán LOD.

---

#### B2.2. Nội dung và phương pháp thực hiện

**Nội dung 1: Khảo sát các công trình liên quan**

- _Mô tả:_ Tìm hiểu tổng quan về các hướng tiếp cận hiện có trong lĩnh vực lưu trữ và truy vấn dữ liệu LOD, đặc biệt là các công trình kết hợp blockchain và phân cụm, từ đó xác định rõ khoảng trống đề tài sẽ tập trung giải quyết.

- _Phương pháp thực hiện:_
  - Đọc và phân tích bài báo gốc [4], tập trung vào kiến trúc đề xuất, bộ dữ liệu sử dụng, thuật toán phân cụm được áp dụng và cách đánh giá hiệu năng truy vấn.
  - Tìm kiếm và đọc thêm một số bài báo liên quan từ IEEE Xplore, ACM Digital Library hoặc Google Scholar về các chủ đề: tối ưu hóa truy vấn SPARQL, blockchain cho quản lý dữ liệu phân tán, phân cụm đồ thị tri thức.
  - Lập bảng tổng hợp: phương pháp sử dụng, bộ dữ liệu, chỉ số đánh giá, ưu điểm và hạn chế của từng công trình để xác định rõ hướng đi của đề tài.

- _Kết quả dự kiến:_ Bảng tổng hợp các công trình liên quan; xác định được khoảng trống cụ thể đề tài sẽ tập trung: so sánh nhiều thuật toán phân cụm và đánh giá định lượng tác động đến hiệu năng truy vấn LOD.

---

**Nội dung 2: Tìm hiểu lý thuyết và công cụ**

- _Mô tả:_ Nắm vững nền tảng lý thuyết về RDF/SPARQL, các thuật toán phân cụm và các thư viện hỗ trợ thực nghiệm, làm cơ sở để triển khai đề tài.

- _Phương pháp thực hiện:_
  - **Về LOD và SPARQL:** Tìm hiểu cấu trúc bộ ba RDF (subject–predicate–object), cách tổ chức đồ thị tri thức, cú pháp và ngữ nghĩa cơ bản của SPARQL; thực hành truy vấn trực tiếp qua endpoint SPARQL công khai của DBpedia.
  - **Về phân cụm:** Tìm hiểu nguyên lý hoạt động, điểm mạnh và giới hạn của một số thuật toán phân cụm phổ biến, tiêu biểu là K-Means (bao gồm biến thể K-Means++ [5]) và DBSCAN; tìm hiểu các chỉ số đánh giá chất lượng phân cụm như Silhouette Score và Davies-Bouldin Index.
  - **Về công cụ:** Tìm hiểu thư viện `scikit-learn` (Python) cho phân cụm, `rdflib` hoặc `SPARQLWrapper` cho xử lý dữ liệu RDF, `pandas`/`numpy` cho xử lý dữ liệu và `matplotlib` cho trực quan hóa kết quả.

- _Kết quả dự kiến:_ Nắm đủ nền tảng lý thuyết để triển khai thực nghiệm; xác định bộ công cụ cụ thể sẽ sử dụng trong các nội dung tiếp theo.

---

**Nội dung 3: Thu thập dữ liệu, tiền xử lý và xây dựng mô hình**

Nội dung này gồm hai phần được thực hiện song song:

**Nội dung 3a: Thu thập và tiền xử lý dữ liệu LOD**

- _Mô tả:_ Thu thập một tập con dữ liệu LOD từ nguồn công khai, làm sạch và chuyển đổi về dạng biểu diễn số phù hợp cho bước phân cụm.

- _Phương pháp thực hiện:_
  - Tải dữ liệu từ DBpedia hoặc Wikidata (dưới dạng tệp RDF Turtle/N-Triples hoặc truy vấn qua SPARQL endpoint) với phạm vi chủ đề cụ thể (ví dụ: dữ liệu về con người, tổ chức hoặc địa điểm) để có bộ dữ liệu kích thước vừa đủ cho thực nghiệm.
  - Phân tích cấu trúc dữ liệu RDF, xác định các thuộc tính (predicate) xuất hiện thường xuyên, loại bỏ triple thiếu giá trị và chuẩn hóa URI.
  - Chuyển đổi dữ liệu RDF sang dạng ma trận đặc trưng số: mỗi thực thể được biểu diễn bằng một vector dựa trên tần suất xuất hiện hoặc sự có mặt của các predicate.

- _Kết quả dự kiến:_ Bộ dữ liệu LOD đã làm sạch và chuyển đổi thành công, sẵn sàng cho bước phân cụm.

**Nội dung 3b: Xây dựng mô hình phân cụm và lưu trữ lai**

- _Mô tả:_ Áp dụng một số thuật toán phân cụm lên bộ dữ liệu đã chuẩn bị, xây dựng cấu trúc lưu trữ lai lấy cảm hứng từ mô hình blockchain.

- _Phương pháp thực hiện:_
  - Áp dụng ít nhất hai thuật toán phân cụm (K-Means và DBSCAN hoặc thuật toán tương đương) lên ma trận đặc trưng; thực hiện điều chỉnh siêu tham số bằng phương pháp Elbow và phân tích Silhouette.
  - Đánh giá và so sánh chất lượng phân cụm qua Silhouette Score và Davies-Bouldin Index.
  - Xây dựng cấu trúc lưu trữ lai: mỗi cụm được lưu vào một đơn vị lưu trữ riêng (off-chain); xây dựng bảng chỉ mục mô phỏng cơ chế hash-linking của blockchain, trong đó mỗi mục chỉ mục chứa giá trị băm (hash) của dữ liệu cụm tương ứng nhằm đảm bảo tính toàn vẹn.

- _Kết quả dự kiến:_ Mô hình phân cụm hoạt động được trên bộ dữ liệu LOD thực; cấu trúc lưu trữ lai với chỉ mục toàn vẹn được xây dựng thành công.

---

**Nội dung 4: Thực nghiệm, đánh giá và tổng hợp**

- _Mô tả:_ Đánh giá định lượng tác động của phân cụm đến hiệu năng truy vấn, so sánh giữa các phương án và tổng hợp kết quả vào báo cáo hoàn chỉnh.

- _Phương pháp thực hiện:_
  - Thiết kế một tập câu truy vấn thử nghiệm đại diện cho các dạng truy vấn thực tế (truy vấn theo loại thực thể, theo thuộc tính, truy vấn kết hợp nhiều điều kiện).
  - So sánh thời gian truy vấn trung bình giữa ba phương án: (i) duyệt toàn bộ dữ liệu không qua phân cụm, (ii) dùng K-Means + chỉ mục, (iii) dùng DBSCAN + chỉ mục (hoặc thuật toán thay thế nếu cần).
  - Đánh giá thêm tỉ lệ cụm liên quan được truy cập trên tổng số cụm (cluster hit ratio) và độ phủ kết quả (recall) để đảm bảo chất lượng truy vấn không bị giảm khi thu hẹp không gian tìm kiếm.
  - So sánh kết quả định lượng với các nhận định từ bài báo gốc [4], rút ra nhận xét về tính phù hợp của từng thuật toán.
  - Tổng hợp kết quả và hoàn thiện báo cáo.

- _Kết quả dự kiến:_ Bộ kết quả thực nghiệm định lượng so sánh ít nhất ba phương án truy vấn; nhận xét rõ ràng về ưu nhược điểm của từng thuật toán phân cụm trong bài toán LOD; báo cáo đồ án đầy đủ.

---

#### B2.3. Kế hoạch thực hiện

| Nội dung                                                    | Thời gian  | Thành viên   |
| ----------------------------------------------------------- | ---------- | ------------ |
| Nội dung 1: Khảo sát công trình liên quan                   | Tuần 1     | Cả nhóm      |
| Nội dung 2: Tìm hiểu lý thuyết và công cụ                   | Tuần 2     | Cả nhóm      |
| Nội dung 3a: Thu thập và tiền xử lý dữ liệu LOD             | Tuần 3     | Thành viên 1 |
| Nội dung 3b: Xây dựng mô hình phân cụm và lưu trữ lai       | Tuần 3–4   | Thành viên 2 |
| Nội dung 4a: Thiết kế thực nghiệm, chạy thử và kiểm tra     | Tuần 5     | Cả nhóm      |
| Nội dung 4b: Đánh giá và so sánh kết quả giữa các phương án | Tuần 6     | Cả nhóm      |
| Viết báo cáo và chuẩn bị slide thuyết trình                 | Tuần 7–8   | Cả nhóm      |
| **Tổng cộng**                                               | **8 tuần** |              |

---

### B3. Kết quả dự kiến

- Một (01) báo cáo đồ án hoàn chỉnh, trình bày cơ sở lý thuyết về LOD, blockchain và phân cụm; mô hình lai đề xuất; quá trình thực nghiệm và so sánh kết quả với bài báo gốc.

- Một (01) bộ dữ liệu LOD đã tiền xử lý từ nguồn công khai (DBpedia hoặc Wikidata), có thể tái sử dụng cho các tìm hiểu tiếp theo trong cùng lĩnh vực.

- Một (01) mô hình phân cụm hoạt động được trên dữ liệu LOD thực, hy vọng cho thấy sự khác biệt có ý nghĩa về chất lượng phân cụm giữa ít nhất hai thuật toán (K-Means và DBSCAN hoặc thuật toán tương đương) qua các chỉ số Silhouette Score và Davies-Bouldin Index.

- Một (01) mô hình lưu trữ lai (off-chain kết hợp chỉ mục toàn vẹn mô phỏng blockchain), hy vọng chứng minh được thông qua thực nghiệm rằng việc phân cụm có thể cải thiện thời gian truy vấn LOD so với phương pháp duyệt toàn bộ không phân cụm.

---

### B4. Tài liệu tham khảo

_(Chỉ liệt kê tài liệu đã được trích dẫn trong thuyết minh, chuẩn IEEE)_

[1] J. Lehmann et al., "DBpedia – A large-scale, multilingual knowledge base extracted from Wikipedia," _Semantic Web_, vol. 6, no. 2, pp. 167–195, 2015, doi: 10.3233/SW-140134.

[2] J. Pérez, M. Arenas, and C. Gutierrez, "Semantics and complexity of SPARQL," _ACM Trans. Database Syst._, vol. 34, no. 3, pp. 1–45, Sep. 2009, doi: 10.1145/1567274.1567278.

[3] X. Liang, S. Shetty, D. Tosh, C. Kamhoua, K. Kwiat, and L. Njilla, "ProvChain: A blockchain-based data provenance architecture in cloud environment with enhanced privacy and availability," in _Proc. 17th IEEE/ACM Int. Symp. Cluster, Cloud Grid Comput. (CCGRID)_, Madrid, Spain, May 2017, pp. 468–477, doi: 10.1109/CCGRID.2017.8.

[4] _(Tên đầy đủ tác giả)_, "A novel blockchain-based clustering model for linked open data storage and retrieval," _Sci. Rep._, 2025. _(Cần cập nhật tên tác giả và DOI đầy đủ từ bài báo gốc)_

[5] D. Arthur and S. Vassilvitskii, "k-means++: The advantages of careful seeding," in _Proc. 18th Annu. ACM-SIAM Symp. Discrete Algorithms (SODA)_, New Orleans, LA, USA, Jan. 2007, pp. 1027–1035.

---

Ngày &nbsp;&nbsp;&nbsp; tháng &nbsp;&nbsp;&nbsp; năm 2025

| Giảng viên hướng dẫn    | Chủ nhiệm đề tài        |
| ----------------------- | ----------------------- |
| _(Ký và ghi rõ họ tên)_ | _(Ký và ghi rõ họ tên)_ |
