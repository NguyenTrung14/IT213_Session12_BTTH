package com.example.demo.it213_session12_lt.book;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@Transactional(readOnly = true)
public class BookService {

    private final BookRepository bookRepository;

    public BookService(BookRepository bookRepository) {
        this.bookRepository = bookRepository;
    }

    public List<BookView> findAll() {
        return bookRepository.findAllByOrderByTitleAsc().stream().map(BookView::from).toList();
    }

    public InventorySummary inventorySummary() {
        List<BookView> books = findAll();
        int totalCopies = books.stream().mapToInt(BookView::stockQuantity).sum();
        return new InventorySummary(books.size(), totalCopies, books);
    }

    public record InventorySummary(int titleCount, int totalCopies, List<BookView> books) {
    }
}
