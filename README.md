# Document Processing & Information Extraction Pipeline (NLP/LLM)

## Tổng quan
Dự án này cung cấp giải pháp tự động hóa việc phân loại tài liệu và trích xuất thông tin quan trọng từ các file định dạng Word (`.docx`) và Excel (`.xlsx`). Hệ thống sử dụng các kỹ thuật Xử lý Ngôn ngữ Tự nhiên (NLP) và Mô hình Ngôn ngữ Lớn (LLM) để hiểu ngữ cảnh, xác định loại tài liệu, và trích xuất các từ khóa hoặc tên cột đặc trưng.

## Tính năng chính
1.  **Đọc dữ liệu đa định dạng**: Hỗ trợ trích xuất văn bản và bảng biểu từ `.docx` và `.xlsx`.
2.  **Trích xuất Metadata**: Lấy thông tin người chỉnh sửa cuối cùng (`last_save_by`), tên file.
3.  **Phân tích thông minh với LLM**:
    -   Sử dụng Prompt Engineering để yêu cầu AI phân tích nội dung.
    -   Xác định loại tài liệu (Tags).
    -   Trích xuất từ khóa/tên cột quan trọng.
    -   Đưa ra lý do chọn và chấm điểm độ tin cậy.
4.  **Chuẩn hóa đầu ra**: Kết quả trả về dưới dạng JSON cấu trúc, dễ dàng xử lý.
5.  **Xuất báo cáo**: Tổng hợp kết quả ra file CSV chuẩn hóa.

## Yêu cầu hệ thống
-   Python 3.10 trở lên.
-   (Khuyên dùng) Một server LLM cục bộ (như Ollama, LM Studio) hoặc OpenAI API Key.

## Cài đặt

1.  Clone repository (nếu có) hoặc tải mã nguồn.
2.  Cài đặt các thư viện phụ thuộc:
    ```bash
    pip install -r requirements.txt
    ```
3.  Cấu hình biến môi trường (nếu cần):
    -   Tạo file `.env` (tùy chọn) để lưu cấu hình API Key nếu dùng dịch vụ cloud.

## Hướng dẫn sử dụng

### 1. Chuẩn bị dữ liệu
Đặt các file `.docx` và `.xlsx` cần xử lý vào một thư mục, ví dụ `data/documents`.

### 2. Chạy chương trình
Sử dụng lệnh sau để chạy pipeline:

```bash
python -m src.main --input_dir data/documents --output_file ket_qua.csv
```

**Các tham số tùy chọn:**
-   `--input_dir`: Thư mục chứa tài liệu đầu vào (bắt buộc).
-   --output_file`: Đường dẫn file CSV kết quả (bắt buộc).
-   `--model_name`: Tên model LLM (mặc định: `vistral`).
-   `--base_url`: Đường dẫn tới server LLM cục bộ (mặc định: `http://localhost:11434/v1` cho Ollama).
-   `--mock`: Chạy chế độ thử nghiệm (không cần LLM thực), sử dụng dữ liệu giả lập.

Ví dụ chạy thử nghiệm (không cần cài đặt LLM):
```bash
python -m src.main --input_dir data/documents --output_file ket_qua_test.csv --mock
```

## Cấu hình LLM Cục bộ (Local LLM)
Để đảm bảo quyền riêng tư và tiết kiệm chi phí, dự án hỗ trợ kết nối với các mô hình chạy cục bộ thông qua giao thức tương thích OpenAI.

### Khuyến nghị Model:
Đối với tiếng Việt, các model sau được khuyến nghị:
1.  **Vistral-7B-Chat** (Vietmistral): Tinh chỉnh tốt cho tiếng Việt.
2.  **PhoGPT-4B-Chat**: Model nhỏ gọn chuyên tiếng Việt.
3.  **Llama-3-8B-Instruct**: Hiệu năng tổng quát rất tốt, hỗ trợ tiếng Việt khá.
4.  **Qwen1.5-7B-Chat**: Hỗ trợ đa ngôn ngữ cực tốt.

### Hướng dẫn cài đặt với Ollama:
1.  Tải và cài đặt [Ollama](https://ollama.com/).
2.  Mở terminal và tải model (ví dụ Vistral hoặc Llama3):
    ```bash
    ollama pull vistral
    # hoặc
    ollama pull llama3
    ```
3.  Chạy server Ollama (mặc định chạy ngầm ở port 11434).
4.  Chạy chương trình với tham số model tương ứng:
    ```bash
    python -m src.main --input_dir data/documents --output_file ket_qua.csv --model_name vistral
    ```

## Cấu trúc dữ liệu đầu ra (CSV)
File CSV kết quả sẽ có các cột sau:
-   `keyword`: Từ khóa hoặc tên cột được trích xuất.
-   `reason`: Lý do AI chọn từ khóa này.
-   `score`: Điểm đánh giá độ quan trọng (thang 1-10).
-   `filename`: Tên file gốc.
-   `tags`: Loại tài liệu (ví dụ: "Bảng lương", "Hợp đồng").
-   `last_save_by`: Người chỉnh sửa cuối cùng (metadata).
-   `file_path`: Đường dẫn đầy đủ tới file.

## Phát triển
-   Mã nguồn nằm trong thư mục `src/`.
-   `extractor.py`: Xử lý đọc file.
-   `llm_processor.py`: Tương tác với LLM và xử lý Prompt.
-   `exporter.py`: Xuất dữ liệu ra CSV.
-   `main.py`: Luồng xử lý chính.
