package com.example.demo.it213_session12_lt.book;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/books")
public class BookController {

    private final BookService bookService;

    public BookController(BookService bookService) {
        this.bookService = bookService;
    }

    @GetMapping
    public List<BookView> findAll() {
        return bookService.findAll();
    }

    @GetMapping("/summary")
    public BookService.InventorySummary summary() {
        return bookService.inventorySummary();
    }
}
