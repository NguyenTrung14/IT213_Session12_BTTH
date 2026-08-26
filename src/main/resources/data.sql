INSERT INTO books (isbn, title, author, price, stock_quantity)
SELECT '9786041151350', 'Cho toi xin mot ve di tuoi tho', 'Nguyen Nhat Anh', 92000, 18
WHERE NOT EXISTS (SELECT 1 FROM books WHERE isbn = '9786041151350');

INSERT INTO books (isbn, title, author, price, stock_quantity)
SELECT '9786044773580', 'Nha gia kim', 'Paulo Coelho', 79000, 12
WHERE NOT EXISTS (SELECT 1 FROM books WHERE isbn = '9786044773580');

INSERT INTO books (isbn, title, author, price, stock_quantity)
SELECT '9780140449136', 'The Odyssey', 'Homer', 145000, 7
WHERE NOT EXISTS (SELECT 1 FROM books WHERE isbn = '9780140449136');

INSERT INTO books (isbn, title, author, price, stock_quantity)
SELECT '9780132350884', 'Clean Code', 'Robert C. Martin', 420000, 5
WHERE NOT EXISTS (SELECT 1 FROM books WHERE isbn = '9780132350884');
