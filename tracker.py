"""
Book Lending Tracker
A small command-line application for recording books and their lending status.

Data is stored in a JSON file so that the catalogue remains available after
the program closes. The program uses a list of dictionaries and separates
data operations, input/output, and menu control into functions.
"""

import json
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).with_name("books.json")


def load_books(file_path=DATA_FILE):
    """Load saved book records. Return an empty list if no file exists yet."""
    if not file_path.exists():
        return []
    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("The catalogue must contain a list of books.")
        return data
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Warning: catalogue could not be loaded ({error}).")
        return []


def save_books(books, file_path=DATA_FILE):
    """Save all book records as readable JSON."""
    with file_path.open("w", encoding="utf-8") as file:
        json.dump(books, file, indent=4, ensure_ascii=False)


def find_book(books, book_id):
    """Find and return one book by its unique ID, or None if it is missing."""
    for book in books:
        if book["book_id"].casefold() == book_id.strip().casefold():
            return book
    return None


def add_book(books, title, author, book_id):
    """Add a new available book; reject missing details and duplicate IDs."""
    title, author, book_id = title.strip(), author.strip(), book_id.strip()
    if not title or not author or not book_id:
        return False, "Title, author and book ID are required."
    if find_book(books, book_id):
        return False, "A book with this ID already exists."
    books.append({
        "title": title,
        "author": author,
        "book_id": book_id,
        "borrower": None,
        "lending_date": None,
        "status": "available"
    })
    return True, "Book added successfully."


def lend_book(books, book_id, borrower, lending_date=None):
    """Lend an available book and record the borrower and lending date."""
    book = find_book(books, book_id)
    if book is None:
        return False, "Book ID was not found."
    if book["status"] == "lent":
        return False, "This book is already lent out."
    borrower = borrower.strip()
    if not borrower:
        return False, "Borrower name is required."
    book["borrower"] = borrower
    book["lending_date"] = lending_date or date.today().isoformat()
    book["status"] = "lent"
    return True, "Book lent successfully."


def return_book(books, book_id):
    """Mark a lent book as available and clear its current borrower details."""
    book = find_book(books, book_id)
    if book is None:
        return False, "Book ID was not found."
    if book["status"] != "lent":
        return False, "This book is not currently lent out."
    book["status"] = "available"
    book["borrower"] = None
    book["lending_date"] = None
    return True, "Book returned successfully."


def count_lent_books(books):
    """Return the number of records whose current status is lent."""
    return sum(1 for book in books if book["status"] == "lent")


def display_books(books, lent_only=False):
    """Print either the full catalogue or only the books currently lent out."""
    selected = [book for book in books
                if not lent_only or book["status"] == "lent"]
    if not selected:
        print("No matching books found.")
        return
    print("\n" + "-" * 78)
    print(f"{'ID':<12} {'TITLE':<23} {'AUTHOR':<18} {'STATUS':<11} BORROWER")
    print("-" * 78)
    for book in selected:
        borrower = book["borrower"] or "-"
        print(f"{book['book_id']:<12} {book['title'][:22]:<23} "
              f"{book['author'][:17]:<18} {book['status']:<11} {borrower}")
        if book["status"] == "lent":
            print(f"    Lending date: {book['lending_date']}")
    print("-" * 78)
    print(f"Books shown: {len(selected)} | Currently lent: {count_lent_books(books)}")


def search_books(books, search_term):
    """Return books whose title or author contains the search text."""
    term = search_term.strip().casefold()
    if not term:
        return []
    return [book for book in books
            if term in book["title"].casefold()
            or term in book["author"].casefold()]


def get_menu_choice():
    """Display the menu and safely return the user's selection."""
    print("\nBOOK LENDING TRACKER")
    print("[1] Add book")
    print("[2] Lend book")
    print("[3] Return book")
    print("[4] View catalogue")
    print("[5] View lent books")
    print("[6] Search by title or author")
    print("[7] Show lending summary")
    print("[8] Exit")
    return input("Choose an option: ").strip()


def run_tracker(file_path=DATA_FILE):
    """Run the application menu until the user chooses to exit."""
    books = load_books(file_path)
    while True:
        choice = get_menu_choice()
        if choice == "1":
            title = input("Book title: ")
            author = input("Author: ")
            book_id = input("Unique book ID / ISBN: ")
            success, message = add_book(books, title, author, book_id)
            print(message)
            if success:
                save_books(books, file_path)
        elif choice == "2":
            book_id = input("Book ID to lend: ")
            borrower = input("Borrower name: ")
            success, message = lend_book(books, book_id, borrower)
            print(message)
            if success:
                save_books(books, file_path)
        elif choice == "3":
            book_id = input("Book ID to return: ")
            success, message = return_book(books, book_id)
            print(message)
            if success:
                save_books(books, file_path)
        elif choice == "4":
            display_books(books)
        elif choice == "5":
            display_books(books, lent_only=True)
        elif choice == "6":
            results = search_books(books, input("Enter title or author: "))
            display_books(results)
        elif choice == "7":
            print(f"Total books: {len(books)}")
            print(f"Currently lent: {count_lent_books(books)}")
            print(f"Currently available: {len(books) - count_lent_books(books)}")
        elif choice == "8":
            save_books(books, file_path)
            print("Catalogue saved. Goodbye.")
            break
        else:
            print("Invalid option. Please choose a number from 1 to 8.")


if __name__ == "__main__":
    run_tracker()
