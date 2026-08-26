package com.example.demo.it213_session12_lt.book;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;

@DataJpaTest
@Import(BookService.class)
class BookServiceTests {

    @Autowired
    private BookRepository repository;

    @Autowired
    private BookService service;

    @Test
    void summarizesTitlesAndCopies() {
        repository.save(new Book("A-1", "Alpha", "Author A", new BigDecimal("10.00"), 3));
        repository.save(new Book("B-2", "Beta", "Author B", new BigDecimal("20.00"), 4));

        BookService.InventorySummary summary = service.inventorySummary();

        assertThat(summary.titleCount()).isEqualTo(2);
        assertThat(summary.totalCopies()).isEqualTo(7);
        assertThat(summary.books()).extracting(BookView::title).containsExactly("Alpha", "Beta");
    }
}
