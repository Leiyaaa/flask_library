import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

db = SQLAlchemy()


class Author(db.Model):
    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(140), nullable=False)
    country = db.Column(db.String(80))
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), nullable=False)
    updated_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), nullable=False)
    books = db.relationship("Book", back_populates="author", cascade="all, delete-orphan")


class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    genre = db.Column(db.String(80))
    year_published = db.Column(db.Integer)
    copies_total = db.Column(db.Integer, nullable=False, default=1)
    copies_available = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), nullable=False)
    updated_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), nullable=False)

    author = db.relationship("Author", back_populates="books")
    loans = db.relationship("Loan", back_populates="book", cascade="all, delete-orphan")


class Loan(db.Model):
    __tablename__ = "loans"

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    reader_name = db.Column(db.String(140), nullable=False)
    reader_email = db.Column(db.String(160), nullable=False)
    loaned_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), nullable=False)
    returned_at = db.Column(db.DateTime)

    book = db.relationship("Book", back_populates="loans")


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "dev-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/campus_library",
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    @app.route("/")
    def index():
        books = Book.query.order_by(Book.id.desc()).all()
        return render_template("books.html", books=books)

    @app.route("/books/<int:book_id>")
    def book_detail(book_id):
        book = Book.query.get_or_404(book_id)
        return render_template("book_detail.html", book=book)

    @app.route("/books/new", methods=["GET", "POST"])
    def book_create():
        authors = Author.query.order_by(Author.full_name).all()
        if request.method == "POST":
            book = Book(
                author_id=int(request.form["author_id"]),
                title=request.form["title"].strip(),
                genre=request.form.get("genre", "").strip(),
                year_published=int(request.form["year_published"] or 0) or None,
                copies_total=int(request.form["copies_total"]),
                copies_available=int(request.form["copies_available"]),
            )
            db.session.add(book)
            db.session.commit()
            flash("Книгу додано.", "success")
            return redirect(url_for("book_detail", book_id=book.id))
        return render_template("book_form.html", book=None, authors=authors)

    @app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
    def book_edit(book_id):
        book = Book.query.get_or_404(book_id)
        authors = Author.query.order_by(Author.full_name).all()
        if request.method == "POST":
            book.author_id = int(request.form["author_id"])
            book.title = request.form["title"].strip()
            book.genre = request.form.get("genre", "").strip()
            book.year_published = int(request.form["year_published"] or 0) or None
            book.copies_total = int(request.form["copies_total"])
            book.copies_available = int(request.form["copies_available"])
            db.session.commit()
            flash("Книгу оновлено. Поле updated_at змінив тригер PostgreSQL.", "success")
            return redirect(url_for("book_detail", book_id=book.id))
        return render_template("book_form.html", book=book, authors=authors)

    @app.route("/books/<int:book_id>/delete", methods=["POST"])
    def book_delete(book_id):
        book = Book.query.get_or_404(book_id)
        db.session.delete(book)
        db.session.commit()
        flash("Книгу видалено.", "success")
        return redirect(url_for("index"))

    @app.route("/authors/new", methods=["GET", "POST"])
    def author_create():
        if request.method == "POST":
            author = Author(full_name=request.form["full_name"].strip(), country=request.form.get("country", "").strip())
            db.session.add(author)
            db.session.commit()
            flash("Автора додано.", "success")
            return redirect(url_for("index"))
        return render_template("author_form.html")

    @app.route("/loans")
    def loans():
        loan_list = Loan.query.order_by(Loan.id.desc()).all()
        return render_template("loans.html", loans=loan_list)

    @app.route("/books/<int:book_id>/issue", methods=["GET", "POST"])
    def issue(book_id):
        book = Book.query.get_or_404(book_id)
        if request.method == "POST":
            try:
                loan_id = db.session.execute(
                    text("SELECT issue_book(:book_id, :reader_name, :reader_email)"),
                    {
                        "book_id": book.id,
                        "reader_name": request.form["reader_name"].strip(),
                        "reader_email": request.form["reader_email"].strip(),
                    },
                ).scalar_one()
                db.session.commit()
                flash(f"Книгу видано. Створено запис видачі #{loan_id}.", "success")
                return redirect(url_for("loans"))
            except SQLAlchemyError as exc:
                db.session.rollback()
                flash(f"Функція PostgreSQL відхилила операцію: {exc.orig}", "error")
        return render_template("issue_form.html", book=book)

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5001)
