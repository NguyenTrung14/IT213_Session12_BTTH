package com.example.demo.it213_session12_lt.mcp;

import com.example.demo.it213_session12_lt.book.Book;
import com.example.demo.it213_session12_lt.book.BookRepository;
import com.example.demo.it213_session12_lt.book.BookService;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;

import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.assertj.core.api.Assertions.assertThat;

@DataJpaTest
@Import(BookService.class)
class BookReportToolTests {

    @Autowired
    private BookRepository repository;

    @Autowired
    private BookService service;

    @Test
    void exportsMarkdownReport(@TempDir Path tempDir) throws Exception {
        repository.save(new Book("ISBN-1", "MCP Basics", "PTIT", new BigDecimal("99000"), 6));
        BookReportTool tool = new BookReportTool(service, tempDir.toString());

        BookReportTool.ReportResult result = tool.exportBooksReport();

        String markdown = Files.readString(Path.of(result.file()));
        assertThat(markdown).contains("MCP Basics", "ISBN-1", "Tổng số cuốn trong kho: 6");
        assertThat(result.titleCount()).isEqualTo(1);
    }
}
