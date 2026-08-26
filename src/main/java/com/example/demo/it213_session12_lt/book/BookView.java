package com.example.demo.it213_session12_lt.book;

import java.math.BigDecimal;

public record BookView(
        Long id,
        String isbn,
        String title,
        String author,
        BigDecimal price,
        int stockQuantity) {

    public static BookView from(Book book) {
        return new BookView(book.getId(), book.getIsbn(), book.getTitle(), book.getAuthor(),
                book.getPrice(), book.getStockQuantity());
    }
}
