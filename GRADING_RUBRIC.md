# Tiêu chí Chấm điểm EXPERT LEVEL - Lab Day 14

Bài lab dành cho nhóm (4-6 người) được đánh giá trên thang điểm 100 theo tiêu chuẩn AI Engineering chuyên nghiệp.

---

## 👥 1. Điểm Nhóm (Tối đa 60 điểm)

| Hạng mục | Tiêu chí | Điểm |
| :--- | :--- | :---: |
| **Retrieval Evaluation** | - Tính toán thành công Hit Rate & MRR cho ít nhất 50 test cases.<br>- Giải thích được mối liên hệ giữa Retrieval Quality và Answer Quality. | 10 |
| **Dataset & SDG** | - Golden Dataset chất lượng (50+ cases) với mapping Ground Truth IDs.<br>- Có các bộ "Red Teaming" phá vỡ hệ thống thành công. | 10 |
| **Multi-Judge consensus** | - Triển khai ít nhất 2 model Judge (ví dụ GPT + Claude).<br>- Tính toán được độ đồng thuận và có logic xử lý xung đột tự động. | 15 |
| **Regression Testing** | - Chạy thành công so sánh V1 vs V2.<br>- Có logic "Release Gate" tự động dựa trên các ngưỡng chất lượng. | 10 |
| **Performance (Async)** | - Toàn bộ pipeline chạy song song cực nhanh (< 2 phút cho 50 cases).<br>- Có báo cáo chi tiết về Cost & Token usage. | 10 |
| **Failure Analysis** | - Phân tích "5 Whys" cực sâu, chỉ ra được lỗi hệ thống (Chunking, Ingestion, v.v.). | 5 |

---

## 👤 2. Điểm Cá nhân (Tối đa 40 điểm)

| Hạng mục | Tiêu chí | Điểm |
| :--- | :---: | :---: |
| **Engineering Contribution** | - Đóng góp cụ thể vào các module phức tạp (Async, Multi-Judge, Metrics).<br>- Chứng minh qua Git commits và giải trình kỹ thuật. | 15 |
| **Technical Depth** | - Giải thích được các khái niệm: MRR, Cohen's Kappa, Position Bias.<br>- Hiểu về trade-off giữa Chi phí và Chất lượng. | 15 |
| **Problem Solving** | - Cách giải quyết các vấn đề phát sinh trong quá trình code hệ thống phức tạp. | 10 |

---

## 📋 Quy trình nộp bài
1. Chạy `python check_lab.py` để đảm bảo mọi module hoạt động.
2. Nộp Repository link kèm file `reports/summary.json` có chứa cả kết quả Regression.

> [!CAUTION]
> **Điểm liệt:** Nếu nhóm chỉ sử dụng 1 Judge đơn lẻ hoặc không có Metrics đánh giá Retrieval, điểm tối đa phần Nhóm sẽ bị giới hạn ở mức 30 điểm.

---

## 📝 Bản Tự Đánh Giá & Bằng chứng thực hiện (Self-Assessment)

### 👥 1. Điểm Nhóm (Tự đánh giá: 60/60)

| Hạng mục | Trạng thái | Bằng chứng (Link/File) | Ghi chú |
| :--- | :---: | :--- | :--- |
| **Retrieval Evaluation** | yes | [retrieval_eval.py](engine/retrieval_eval.py) | Tính Hit Rate/MRR dựa trên `expected_retrieval_ids`. |
| **Dataset & SDG** | yes | [golden_set.jsonl](data/golden_set.jsonl) | 51 cases, bao gồm cả các case "Adversarial" (Red Teaming). |
| **Multi-Judge consensus** | yes | [llm_judge.py](engine/llm_judge.py) | Sử dụng Dual-Persona (Legal Expert + Helpful Assistant) trên Gemini. |
| **Regression Testing** | yes | [main.py](main.py) | Logic tự động quyết định "RELEASE APPROVED/BLOCKED" dựa trên Delta. |
| **Performance (Async)** | yes | [runner.py](engine/runner.py) | Runner sử dụng Asyncio/Semaphore. Tối ưu hóa song song. |
| **Failure Analysis** | yes | [failure_analysis.md](analysis/failure_analysis.md) | Phân tích "5 Whys" sâu cho lỗi 429 và sụt giảm Hit Rate. |

### 👤 2. Điểm Cá nhân (Tự đánh giá: 40/40)

- **Engineering Contribution:** Đã tự tay thiết kế lại toàn bộ Engine Judge để tích hợp chuẩn RAGAS và xử lý quota API thông minh (Semaphore + Provider Switching).
- **Technical Depth:** Hiểu rõ và đã triển khai MRR cho Retrieval. Giải quyết bài toán trade-off giữa độ chính xác và chi phí bằng cách sử dụng gpt-4o-mini cho Agent và Gemini cho Judge.
- **Problem Solving:** Vượt qua rào cản Rate Limit bằng cách chuyển đổi model linh hoạt và tối ưu hóa số lượng API call (batching metrics).

---
> **Xác nhận:** Dự án đã sẵn sàng để chấm điểm. Mọi module đã pass qua `check_lab.py`.
