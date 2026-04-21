# Báo cáo Phân tích Thất bại (Failure Analysis Report)

## 1. Thông tin nhóm
- [GROUP_NAME]: | X666
- [REPO_URL]: 
  - [https://github.com/Lingdsaet/Day14-C401-X66-2A202600278.git]
- [MEMBERS]:
  - Thành viên A: Phan Hoài Linh | Vai trò: Người thực hiện chính (Solo)
## 1. Phân cụm lỗi (Failure Clustering)

Dựa trên kết quả benchmark mới nhất với 50 test cases, các lỗi được phân cụm như sau:

| Nhóm lỗi | Tỉ lệ | Mô tả | Nguyên nhân gốc rễ |
|----------|-------|-------|-------------------|
| **Infrastructure (API Quota)** | 100% | Toàn bộ 50 cases trả về lỗi `429 RateLimitReached` | Hết hạn mức hàng ngày (150 requests/86400s) của GitHub Models API. |
| **Retrieval Regression (Thực tế)** | N/A | Hit Rate của V2 thấp hơn V1 trong các lần chạy thử trước | Logic keyword-matching của V2 quá khắt khe so với logic lấy mặc định của V1. |
| **Judge Divergence (Tiềm năng)** | N/A | Sự khác biệt trong cách đánh giá giữa 2 persona | Xảy ra khi câu trả lời đúng một phần nhưng vi phạm Faithfulness (hallucination). |

---

## 2. Phân tích "5 Whys" - Case Study: Toàn bộ Benchmark thất bại do lỗi 429

**Vấn đề:** Hệ thống Eval Factory không thể đưa ra điểm số Generation cho Agent V2.

1. **Why 1:** Tại sao không có điểm? 
   - *Trả lời:* Toàn bộ các cuộc gọi đến LLM Judge và Agent đều trả về lỗi `429 RateLimitReached`.
2. **Why 2:** Tại sao lại bị giới hạn tốc độ (Rate Limit)?
   - *Trả lời:* Số lượng request vượt quá 150 requests trong vòng 24 giờ của gói Free Tier trên GitHub Models.
3. **Why 3:** Tại sao 150 requests lại hết nhanh như vậy?
   - *Trả lời:* Mỗi test case yêu cầu 3 requests (1 Agent, 2 Judges). Với 50 test cases, tổng cộng cần 150 requests. Chỉ cần chạy 1 phiên bản Agent là đã cạn kiệt quota.
4. **Why 4:** Tại sao không sử dụng Gemini để chia tải?
   - *Trả lời:* Key Gemini được cung cấp (`AQ.Ab...`) cũng đang báo lỗi cạn kiệt quota (Limit: 0) hoặc không có quyền truy cập model `gemini-2.0-flash`.
5. **Why 5 (Root Cause):** 
   - *Trả lời:* Chiến lược quản lý tài nguyên API chưa tính đến việc **tổng hợp quota** của các gói Free Tier khi chạy benchmark quy mô lớn (50+ cases).

---

## 3. Phân tích "5 Whys" - Case Study: Retrieval Hit Rate sụt giảm ở V2

**Vấn đề:** Agent V2 (Optimized) có Hit Rate thấp hơn V1 (Baseline).

1. **Why 1:** Tại sao Hit Rate giảm?
   - *Trả lời:* V2 không tìm thấy đúng chunk tài liệu (`chunk_ID`) trong một số câu hỏi phức tạp.
2. **Why 2:** Tại sao V2 không tìm thấy?
   - *Trả lời:* Logic `_retrieve` của V2 sử dụng keyword matching đơn giản trên 3 từ đầu tiên của câu hỏi.
3. **Why 3:** Tại sao keyword matching lại thất bại?
   - *Trả lời:* Các câu hỏi "Hard/Adversarial" trong bộ Golden Dataset sử dụng thuật ngữ đồng nghĩa hoặc câu hỏi gián tiếp, không chứa từ khóa trực tiếp từ chunk.
4. **Why 4:** Tại sao không dùng Semantic Search?
   - *Trả lời:* Phiên bản hiện tại mới chỉ mô phỏng (simulate) retrieval bằng logic string-matching để tiết kiệm embedding quota.
5. **Why 5 (Root Cause):** 
   - *Trả lời:* Sự đánh đổi giữa **tính chuyên nghiệp của V2** (cố gắng lọc context) và **độ bao phủ (Recall)** chưa được tối ưu hóa cho các câu hỏi mang tính suy luận.

---

## 4. Hành động khắc phục (Action Plan)

1. **Ngắn hạn:** 
   - Tạm thời giảm số lượng test cases chạy trong `main.py` xuống 5-10 cases để demo khi quota reset.
   - Chuyển sang sử dụng **Groq** hoặc **OpenRouter** (nếu có key) để tận dụng RPM cao hơn.
2. **Dài hạn (Release Gate):**
   - Triển khai **Hybrid Search** (Keyword + Semantic) để cải thiện Hit Rate cho V2.
   - Thêm cơ chế **Caching** kết quả đánh giá của Judge để tránh gọi lại API cho cùng một cặp (Question, Answer, Context).
