package com.example.demo.it213_session12_lt.mcp;

import com.example.demo.it213_session12_lt.book.BookService;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.ai.mcp.annotation.McpResource;
import org.springframework.stereotype.Component;

@Component
public class BookInventoryResource {

    private final BookService bookService;
    private final ObjectMapper objectMapper = new ObjectMapper();

    public BookInventoryResource(BookService bookService) {
        this.bookService = bookService;
    }

    @McpResource(
            uri = "books://inventory",
            name = "book-inventory",
            title = "Book Store Inventory",
            description = "Read-only JSON snapshot of all books and current stock quantities",
            mimeType = "application/json")
    public String readInventory() throws JsonProcessingException {
        return objectMapper.writerWithDefaultPrettyPrinter().writeValueAsString(bookService.inventorySummary());
    }
}
