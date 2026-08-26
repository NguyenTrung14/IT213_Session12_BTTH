# Báo cáo thực hành Session 12 - MCP cơ bản

## Thông tin sinh viên

- Họ và tên: `[Điền họ tên]`
- Mã sinh viên: `[Điền mã sinh viên]`
- Lớp: `[Điền lớp]`

## 1. Mục tiêu và kiến trúc

Bài thực hành xây dựng một ứng dụng Spring Boot duy nhất quản lý tồn kho sách. Dữ liệu được lưu trong MySQL. MCP Server chạy qua STDIO, cung cấp Resource chỉ đọc `books://inventory` và Tool `export_books_report`. Spring AI đóng vai trò MCP Client: đọc Resource để tạo ngữ cảnh cho ChatModel và chuyển Tool của MCP Server cho mô hình khi người dùng yêu cầu xuất báo cáo.

Luồng chính:

```text
Người dùng -> REST /api/ai/ask -> Spring AI
                                -> MCP Resource -> MySQL
                                -> MCP Tool -> reports/books-report.md
```

## 2. Kết quả Phần 1 - MCP Client

- Đã chuẩn bị cấu hình FileSystem MCP Server và GitHub MCP Server.
- Thao tác cần minh chứng: đọc tệp qua Resource, gọi Tool tạo tệp, đọc dữ liệu repository/issue qua GitHub Tool.
- Ảnh: `evidence/01-client-servers.png`, `evidence/02-resource-tool-open-source.png`.

## 3. Kết quả Phần 2 - MCP Server và MySQL

- Bảng `books` gồm: `id`, `isbn`, `title`, `author`, `price`, `stock_quantity`.
- Project nạp 4 đầu sách mẫu, tổng tồn kho 42 cuốn.
- Resource `books://inventory` chỉ đọc và trả JSON.
- Thông tin kết nối DB lấy từ biến môi trường, không nằm trong mã nguồn.
- Ảnh: `evidence/03-mysql-books.png`, `evidence/04-mcp-resource.png`.

## 4. Kết quả Phần 3 - Spring AI

Profile `ai-client` khởi tạo chính file JAR của project dưới profile `mcp-server`. `AiBookAssistant` gọi `readResource` để lấy dữ liệu thật, ghép dữ liệu đó vào prompt và yêu cầu AI không bịa ngoài Resource. Endpoint thử nghiệm là `POST /api/ai/ask`.

Câu hỏi mẫu: `Trong kho có bao nhiêu đầu sách và tổng cộng bao nhiêu cuốn?`

Kết quả mong đợi theo dữ liệu mẫu: 4 đầu sách, tổng cộng 42 cuốn. Ảnh: `evidence/05-ai-answer.png`.

## 5. Kết quả Phần 4 - Tool xuất báo cáo

Tool `export_books_report` đọc dữ liệu hiện tại và tạo `reports/books-report.md`. Đường dẫn được cố định trong thư mục báo cáo để tránh việc AI ghi tùy ý ra ngoài project. Tool trả về đường dẫn file, số đầu sách và tổng số cuốn.

Câu lệnh mẫu: `Hãy tóm tắt tồn kho và xuất báo cáo Markdown.`

Ảnh: `evidence/06-tool-report.png`, `evidence/07-report-file.png`.

## 6. Kiểm thử

Ngày 26/08/2026, lệnh `.\gradlew.bat test` đã hoàn thành với trạng thái `BUILD SUCCESSFUL`. Ba bài test kiểm tra Spring context, phép tổng hợp tồn kho và file Markdown được xuất đúng nội dung. Ảnh: `evidence/08-tests.png`.

## 7. Kết luận

Project đã thể hiện đủ ba thành phần MCP chính ở mức cơ bản: Client kết nối Server; Resource cung cấp dữ liệu chỉ đọc; Tool thực hiện hành động xuất file. Kiến trúc vẫn là một project Spring Boot thông thường, sử dụng profile để tách vai trò tiến trình MCP Server và ứng dụng AI Client.
