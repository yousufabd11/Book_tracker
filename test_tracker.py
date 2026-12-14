"""Automated unit tests for the Book Lending Tracker."""
# These tests check the tracker functions directly, without using the menu.
import tempfile
import unittest
from pathlib import Path

from tracker import (
    add_book, lend_book, return_book, find_book, count_lent_books,
    search_books, save_books, load_books
)


class BookTrackerTests(unittest.TestCase):
    def setUp(self):
        # Give each test a fresh catalogue with two available books.
        self.books = []
        add_book(self.books, "Python Guide", "A. Ahmed", "A001")
        add_book(self.books, "Python Basics", "A. Writer", "A002")

    def test_add_valid_book(self):
        # A valid new book should be added to the catalogue.
        success, _ = add_book(self.books, "Clean Code", "Robert Martin", "A003")
        self.assertTrue(success)
        self.assertEqual(len(self.books), 3)

    def test_reject_duplicate_id(self):
        # Book IDs must be unique so each book can be found correctly.
        success, message = add_book(self.books, "Another Book", "Someone", "A001")
        self.assertFalse(success)
        self.assertIn("already exists", message)
        self.assertEqual(len(self.books), 2)

    def test_reject_blank_required_field(self):
        # The title, author, and ID cannot be left blank.
        success, _ = add_book(self.books, "", "Author", "A003")
        self.assertFalse(success)

    def test_lend_available_book(self):
        # Lending should update both the status and lending date.
        success, _ = lend_book(self.books, "A001", "Sam", "2026-12-05")
        self.assertTrue(success)
        book = find_book(self.books, "A001")
        assert book is not None
        self.assertEqual(book["status"], "lent")
        self.assertEqual(book["lending_date"], "2026-12-05")

    def test_prevent_second_loan(self):
        # A lent book should keep its first borrower.
        lend_book(self.books, "A001", "Sam", "2026-12-05")
        success, _ = lend_book(self.books, "A001", "Alex", "2026-12-06")
        self.assertFalse(success)
        book = find_book(self.books, "A001")
        assert book is not None
        self.assertEqual(book["borrower"], "Sam")

    def test_return_book_clears_loan_details(self):
        # Returning changes the status and removes current loan details.
        lend_book(self.books, "A001", "Sam", "2026-12-05")
        success, _ = return_book(self.books, "A001")
        self.assertTrue(success)
        book = find_book(self.books, "A001")
        assert book is not None
        self.assertEqual(book["status"], "available")
        self.assertIsNone(book["borrower"])
        self.assertIsNone(book["lending_date"])

    def test_cannot_return_available_book(self):
        # Returning an available book should be rejected.
        success, _ = return_book(self.books, "A002")
        self.assertFalse(success)

    def test_unknown_id(self):
        # An ID that is not in the catalogue should not be lent.
        success, _ = lend_book(self.books, "NO-ID", "Sam")
        self.assertFalse(success)

    def test_lent_count(self):
        # The summary count should include books marked as lent.
        lend_book(self.books, "A001", "Sam", "2026-12-05")
        self.assertEqual(count_lent_books(self.books), 1)

    def test_search_title_and_author_case_insensitive(self):
        # Search should find text in either field, regardless of letter case.
        self.assertEqual(len(search_books(self.books, "GuiDe")), 1)
        self.assertEqual(len(search_books(self.books, "Writer")), 1)

    def test_reject_blank_borrower(self):
        # Lending needs a borrower's name.
        success, _ = lend_book(self.books, "A001", "   ")
        self.assertFalse(success)

    def test_empty_search_term(self):
        # A blank search should not return every book by accident.
        results = search_books(self.books, "")
        self.assertEqual(results, [])

    def test_zero_lent_books(self):
        # A new catalogue has no lent books.
        self.assertEqual(count_lent_books(self.books), 0)

    def test_json_persistence(self):
        # Saving and loading should keep the same book records.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            save_books(self.books, path)
            loaded = load_books(path)
            self.assertEqual(loaded, self.books)


if __name__ == "__main__":
    # Run these tests when this test file is started directly.
    unittest.main(verbosity=2)

