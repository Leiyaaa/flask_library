CREATE TABLE IF NOT EXISTS authors (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(140) NOT NULL,
    country VARCHAR(80),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE CASCADE,
    title VARCHAR(180) NOT NULL,
    genre VARCHAR(80),
    year_published INTEGER,
    copies_total INTEGER NOT NULL DEFAULT 1 CHECK (copies_total >= 0),
    copies_available INTEGER NOT NULL DEFAULT 1 CHECK (copies_available >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (copies_available <= copies_total)
);

CREATE TABLE IF NOT EXISTS loans (
    id SERIAL PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    reader_name VARCHAR(140) NOT NULL,
    reader_email VARCHAR(160) NOT NULL,
    loaned_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    returned_at TIMESTAMP
);

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_authors_updated_at ON authors;
CREATE TRIGGER trg_authors_updated_at
BEFORE UPDATE ON authors
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_books_updated_at ON books;
CREATE TRIGGER trg_books_updated_at
BEFORE UPDATE ON books
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE OR REPLACE FUNCTION issue_book(p_book_id INTEGER, p_reader_name VARCHAR, p_reader_email VARCHAR)
RETURNS INTEGER AS $$
DECLARE
    v_available INTEGER;
    v_loan_id INTEGER;
BEGIN
    SELECT copies_available INTO v_available
    FROM books
    WHERE id = p_book_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Book with id % does not exist', p_book_id;
    END IF;

    IF v_available <= 0 THEN
        RAISE EXCEPTION 'No available copies for book id %', p_book_id;
    END IF;

    UPDATE books
    SET copies_available = copies_available - 1
    WHERE id = p_book_id;

    INSERT INTO loans (book_id, reader_name, reader_email)
    VALUES (p_book_id, p_reader_name, p_reader_email)
    RETURNING id INTO v_loan_id;

    RETURN v_loan_id;
END;
$$ LANGUAGE plpgsql;

INSERT INTO authors (full_name, country) VALUES
('Ліна Костенко', 'Україна'),
('Джордж Орвелл', 'Велика Британія')
ON CONFLICT DO NOTHING;

INSERT INTO books (author_id, title, genre, year_published, copies_total, copies_available)
SELECT a.id, 'Маруся Чурай', 'Історичний роман', 1979, 4, 4
FROM authors a WHERE a.full_name = 'Ліна Костенко'
ON CONFLICT DO NOTHING;

INSERT INTO books (author_id, title, genre, year_published, copies_total, copies_available)
SELECT a.id, '1984', 'Антиутопія', 1949, 3, 3
FROM authors a WHERE a.full_name = 'Джордж Орвелл'
ON CONFLICT DO NOTHING;
