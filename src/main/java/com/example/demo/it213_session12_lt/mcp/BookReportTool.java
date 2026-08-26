package com.example.demo.it213_session12_lt.mcp;

import com.example.demo.it213_session12_lt.book.BookService;
import com.example.demo.it213_session12_lt.book.BookView;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.OffsetDateTime;

@Component
public class BookReportTool {

    private final BookService bookService;
    private final Path reportDirectory;

    public BookReportTool(BookService bookService,
                          @Value("${app.report-directory:reports}") String reportDirectory) {
        this.bookService = bookService;
        this.reportDirectory = Path.of(reportDirectory).toAbsolutePath().normalize();
    }

    @McpTool(
            name = "export_books_report",
            title = "Export books report",
            description = "Export the current MySQL book inventory to a Markdown file",
            generateOutputSchema = true,
            annotations = @McpTool.McpAnnotations(
                    readOnlyHint = false,
                    destructiveHint = false,
                    idempotentHint = true,
                    openWorldHint = false))
    public ReportResult exportBooksReport() throws IOException {
        BookService.InventorySummary summary = bookService.inventorySummary();
        Files.createDirectories(reportDirectory);
        Path output = reportDirectory.resolve("books-report.md").normalize();
        if (!output.startsWith(reportDirectory)) {
            throw new IOException("Invalid report output path");
        }

        StringBuilder markdown = new StringBuilder()
                .append("# Báo cáo tồn kho sách\n\n")
                .append("- Thời điểm xuất: ").append(OffsetDateTime.now()).append("\n")
                .append("- Số đầu sách: ").append(summary.titleCount()).append("\n")
                .append("- Tổng số cuốn trong kho: ").append(summary.totalCopies()).append("\n\n")
                .append("| ISBN | Tên sách | Tác giả | Giá (VND) | Tồn kho |\n")
                .append("|---|---|---|---:|---:|\n");

        for (BookView book : summary.books()) {
            markdown.append("| ").append(escape(book.isbn()))
                    .append(" | ").append(escape(book.title()))
                    .append(" | ").append(escape(book.author()))
                    .append(" | ").append(book.price().setScale(0, RoundingMode.HALF_UP).toPlainString())
                    .append(" | ").append(book.stockQuantity()).append(" |\n");
        }

        Files.writeString(output, markdown.toString(), StandardCharsets.UTF_8);
        return new ReportResult(output.toString(), summary.titleCount(), summary.totalCopies());
    }

    private String escape(String value) {
        return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ");
    }

    public record ReportResult(String file, int titleCount, int totalCopies) {
    }
}
