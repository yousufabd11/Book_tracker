
"""Black-box menu/integration tests: test observable user behaviour."""
# These tests use menu inputs and check what a person would see or save.
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tracker import run_tracker


class BookTrackerBlackBoxTests(unittest.TestCase):

    def run_app(self, inputs, path):
        # Replace keyboard input and capture printed output for the test.
        output = StringIO()
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                run_tracker(path)
        return output.getvalue()

    def test_user_can_add_book_and_see_it_in_catalogue(self):
        # Add a book, open the catalogue, and check the displayed details.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(
                ["1", "Python Programming", "John Smith", "2001", "4", "8"], path
            )
            self.assertIn("Book added successfully", output)
            self.assertIn("Python Programming", output)
            self.assertIn("available", output)

    def test_user_can_lend_and_view_borrowed_book(self):
        # Lend a book and check that the lent list shows its borrower.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(
                ["1", "Python Programming", "John Smith", "2001",
                 "2", "2001", "Yousuf", "5", "8"], path
            )
            self.assertIn("Book lent successfully", output)
            self.assertIn("Yousuf", output)
            self.assertIn("lent", output)

    def test_user_cannot_lend_same_book_twice(self):
        # The second attempt should fail without replacing the first borrower.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(
                ["1", "Python Programming", "John Smith", "2001",
                 "2", "2001", "Yousuf",
                 "2", "2001", "Ahmed", "8"], path
            )
            self.assertIn("already lent out", output)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved[0]["borrower"], "Yousuf")

    def test_user_can_search_by_author(self):
        # Searching for an author's name should show their book.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(
                ["1", "Python Programming", "John Smith", "2001",
                 "6", "SMITH", "8"], path
            )
            self.assertIn("Python Programming", output)

    def test_user_can_return_book_and_catalogue_updates(self):
        # Return a lent book and check both the screen and saved data.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(
                ["1", "Python Programming", "John Smith", "2001",
                 "2", "2001", "Yousuf",
                 "3", "2001", "4", "8"], path
            )
            self.assertIn("Book returned successfully", output)
            self.assertIn("available", output)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertIsNone(saved[0]["borrower"])

    def test_user_sees_empty_search_message(self):
        # A search with no matches should give a clear message.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(["6", "unknown title", "8"], path)
            self.assertIn("No matching books found", output)

    def test_user_sees_invalid_menu_message(self):
        # An option outside the menu should be rejected.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"
            output = self.run_app(["0", "8"], path)
            self.assertIn("Invalid option", output)

    def test_data_is_still_available_after_restarting_program(self):
        # The saved catalogue should load when the app is run again.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "books.json"

            first_output = self.run_app(
                ["1", "Python Programming", "John Smith", "2001", "8"], path
            )

            second_output = self.run_app(["4", "8"], path)
            self.assertIn("Python Programming", second_output)


if __name__ == "__main__":
    # Run these menu tests when this test file is started directly.
    unittest.main(verbosity=2)
