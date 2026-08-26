# IT213 Session 12 - MCP cơ bản với Spring Boot

Project một khối (không microservice) minh họa đầy đủ luồng bài tập: MySQL -> MCP Resource -> Spring AI -> MCP Tool -> báo cáo Markdown.

## 1. Thành phần đã hoàn thành

- Spring Boot 4.1.1, Java 21, Spring AI 2.0.1 và Gradle.
- MySQL với bảng `books` và 4 bản ghi mẫu được nạp tự động.
- MCP Server chạy qua STDIO.
- Resource chỉ đọc `books://inventory`, trả về JSON gồm số đầu sách, tổng số cuốn và danh sách tồn kho.
- Tool `export_books_report`, xuất `reports/books-report.md` và không nhận đường dẫn tùy ý từ AI.
- MCP Client trong cùng project, đọc Resource trước khi gửi ngữ cảnh cho ChatModel và cho phép model gọi Tool.
- REST API để kiểm tra dữ liệu và hỏi AI.
- Docker Compose, cấu hình AI Client mẫu, báo cáo mẫu và kiểm thử tự động.

## 2. Yêu cầu môi trường

- JDK 21 trở lên.
- Docker Desktop (để chạy MySQL) hoặc MySQL 8.x cài sẵn.
- Khóa OpenAI chỉ cần cho Phần 3-4.
- Một AI Client hỗ trợ MCP cho Phần 1, ví dụ Claude Desktop.

Không ghi khóa API hay mật khẩu thật vào Git. Project đọc chúng từ biến môi trường.

## 3. Chạy nhanh với MySQL

### Bước 1 - Khởi động MySQL

```powershell
docker compose up -d
```

Tài khoản học tập mặc định trong `compose.yaml`:

- Database: `book_store`
- User: `bookapp`
- Password: `bookpass`
- Port: `3306`

### Bước 2 - Build và kiểm thử

```powershell
.\gradlew.bat clean test bootJar
```

### Bước 3 - Kiểm tra ứng dụng dữ liệu thường

```powershell
.\gradlew.bat bootRun
```

Mở:

- `GET http://localhost:8080/api/books`
- `GET http://localhost:8080/api/books/summary`

### Bước 4 - Chạy MCP Server STDIO

MCP Server không được chạy trong cửa sổ rồi gõ tay như HTTP server. AI Client sẽ khởi tạo tiến trình này bằng lệnh:

```powershell
java -jar build/libs/IT213_Session12_LT-0.0.1-SNAPSHOT.jar --spring.profiles.active=mcp-server
```

Sao chép `mcp-client-config.example.json`, đổi `ABSOLUTE_PATH_TO_PROJECT` thành đường dẫn tuyệt đối, rồi đưa phần `mcpServers` vào cấu hình AI Client. Khởi động lại client và kiểm tra:

1. Resource `books://inventory` xuất hiện.
2. Tool `export_books_report` xuất hiện.
3. Đọc Resource và hỏi: `Trong kho có bao nhiêu đầu sách và tổng cộng bao nhiêu cuốn?`
4. Gọi Tool rồi mở `reports/books-report.md`.

## 4. Chạy demo không cần MySQL

Profile `demo` dùng H2 cục bộ, hữu ích để kiểm tra Resource/Tool khi máy chưa có Docker. Đây chỉ là chế độ thử; bài nộp chính vẫn dùng MySQL.

```powershell
java -jar build/libs/IT213_Session12_LT-0.0.1-SNAPSHOT.jar --spring.profiles.active=mcp-server,demo
```

Khi cấu hình AI Client cho demo, thêm `,demo` vào giá trị của `--spring.profiles.active`.

## 5. Tích hợp Spring AI trong cùng project

Build JAR trước, sau đó đặt biến môi trường và chạy profile `ai-client`:

```powershell
$env:OPENAI_API_KEY="sk-..."
$env:MCP_SERVER_JAR=(Resolve-Path '.\build\libs\IT213_Session12_LT-0.0.1-SNAPSHOT.jar').Path
.\gradlew.bat bootRun --args='--spring.profiles.active=ai-client'
```

Hỏi về tồn kho:

```powershell
$body = @{ question = 'Trong kho có bao nhiêu đầu sách?' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://localhost:8080/api/ai/ask' -ContentType 'application/json' -Body $body
```

Yêu cầu AI thực hiện cả chuỗi Resource -> tổng hợp -> Tool:

```powershell
$body = @{ question = 'Hãy tóm tắt tồn kho và xuất báo cáo Markdown.' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://localhost:8080/api/ai/ask' -ContentType 'application/json' -Body $body
```

`AiBookAssistant` chủ động đọc `books://inventory`, đưa JSON vào prompt, rồi cấp các MCP Tool cho ChatModel. Nhờ vậy câu trả lời dựa trên dữ liệu MySQL thay vì kiến thức tự suy đoán.

## 6. Phần 1 - Khảo sát MCP Server mã nguồn mở

Để đạt cả tiêu chí mở rộng trong bảng chấm điểm, nên cấu hình hai server sau trong AI Client:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "ABSOLUTE_ALLOWED_FOLDER"]
    },
    "github": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "ghcr.io/github/github-mcp-server"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "YOUR_TOKEN"
      }
    }
  }
}
```

Thực hành tối thiểu:

1. FileSystem Resource: đọc một tệp `.txt` trong thư mục được cho phép.
2. FileSystem Tool: tạo một tệp thử nghiệm trong đúng thư mục đó.
3. GitHub Tool: liệt kê issue hoặc đọc nội dung một repository mà token có quyền truy cập.
4. Chụp màn hình danh sách server, Resource và kết quả Tool. Che token trước khi chụp.

## 7. Minh chứng cần chụp

Lưu ảnh trong thư mục `evidence` theo đúng tên:

1. `01-client-servers.png` - AI Client nhận FileSystem/GitHub server.
2. `02-resource-tool-open-source.png` - đọc Resource và gọi Tool ở Phần 1.
3. `03-mysql-books.png` - bảng `books` có dữ liệu mẫu.
4. `04-mcp-resource.png` - nội dung `books://inventory`.
5. `05-ai-answer.png` - AI trả lời đúng số liệu.
6. `06-tool-report.png` - AI gọi `export_books_report`.
7. `07-report-file.png` - nội dung file Markdown đã xuất.
8. `08-tests.png` - dòng `BUILD SUCCESSFUL` của Gradle.

## 8. Cấu trúc chính

```text
src/main/java/.../book     Entity, Repository, Service, REST API
src/main/java/.../mcp      MCP Resource và Tool
src/main/java/.../ai       Spring AI + MCP Client + API hỏi đáp
src/main/resources         Profile, kết nối DB và dữ liệu mẫu
reports                    Báo cáo mẫu và báo cáo sinh lúc chạy
evidence                   Ảnh minh chứng của sinh viên
```

## 9. Kiểm thử

```powershell
.\gradlew.bat test
```

Bộ test kiểm tra phép tổng hợp tồn kho, việc xuất báo cáo Markdown và khả năng khởi tạo toàn bộ Spring context mà không cần khóa API thật.

## 10. Tài liệu kỹ thuật

- [Spring AI MCP Server Boot Starter](https://docs.spring.io/spring-ai/reference/api/mcp/mcp-server-boot-starter-docs.html)
- [Spring AI MCP Client Boot Starter](https://docs.spring.io/spring-ai/reference/api/mcp/mcp-client-boot-starter-docs.html)
- [Spring AI MCP annotations](https://docs.spring.io/spring-ai/reference/api/mcp/mcp-annotations-server.html)
- [MCP Java SDK](https://github.com/modelcontextprotocol/java-sdk)
