"""Automated unit tests for the Book Lending Tracker."""
import tempfile
import unittest
from pathlib import Path

from tracker import (
    add_book, lend_book, return_book, find_book, count_lent_books,
    search_books, save_books, load_books
)


class BookTrackerTests(unittest.TestCase):
    def setUp(self):
        self.books = []
        add_book(self.books, "Python Guide", "A. Ahmed", "A001")
        add_book(self.books, "Python Basics", "A. Writer", "A002")

    def test_add_valid_book(self):
        success, _ = add_book(self.books, "Clean Code", "Robert Martin", "A003")
        self.assertTrue(success)
        self.assertEqual(len(self.books), 3)

    def test_reject_duplicate_id(self):
        success, message = add_book(self.books, "Another Book", "Someone", "A001")
        self.assertFalse(success)
        self.assertIn("already exists", message)
        self.assertEqual(len(self.books), 2)

    def test_reject_blank_required_field(self):
        success, _ = add_book(self.books, "", "Author", "A003")
        self.assertFalse(success)

    def test_lend_available_book(self):
        success, _ = lend_book(self.books, "A001", "Sam", "2026-12-05")
        self.assertTrue(success)
        book = find_book(self.books, "A001")
        assert book is not None
        self.assertEqual(book["status"], "lent")
        self.assertEqual(book["lending_date"], "2026-12-05")

    def test_prevent_second_loan(self):
        lend_book(self.books, "A001", "Sam", "2026-12-05")
        success, _ = lend_book(self.books, "A001", "Alex", "2026-12-06")
        self.assertFalse(success)
        book = find_book(self.books, "A001")
        assert book is not None
        self.assertEqual(book["borrower"], "Sam")

    def test_return_book_clears_loan_details(self):
        lend_book(self.books, "A001", "Sam", "2026-12-05")
        success, _ = return_book(self.books, "A001")
        self.assertTrue(success)
        book = find_book(self.books, "A001")
        assert book is not None
        self.assertEqual(book["status"], "available")
        self.assertIsNone(book["borrower"])
        self.assertIsNone(book["lending_date"])

    def test_cannot_return_available_book(self):
        success, _ = return_book(self.books, "A002")
        self.assertFalse(success)

    def test_unknown_id(self):
        success, _ = lend_book(self.books, "NO-ID", "Sam")
        self.assertFalse(success)

    def test_lent_count(self):
        lend_book(self.books, "A001", "Sam", "2026-12-05")
        self.assertEqual(count_lent_books(self.books), 1)

    def test_search_title_and_author_case_insensitive(self):
        self.assertEqual(len(search_books(self.books, "GuiDe")), 1)
        self.assertEqual(len(search_books(self.books, "Writer")), 1)

    def test_reject_blank_borrower(self):
        success, _ = lend_book(self.books, "A001", "   ")
        self.assertFalse(success)

    def test_empty_search_term(self):
        results = search_books(self.books, "")
        self.assertEqual(results, [])

    def test_zero_lent_books(self):
        self.assertEqual(count_lent_books(self.books), 0)

    def test_json_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            save_books(self.books, path)
            loaded = load_books(path)
            self.assertEqual(loaded, self.books)


if __name__ == "__main__":
    unittest.main(verbosity=2)

