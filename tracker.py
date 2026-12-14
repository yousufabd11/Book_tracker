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

# Keep the saved catalogue beside this Python file.
DATA_FILE = Path(__file__).with_name("books.json")


def load_books(file_path=DATA_FILE):
    """Load saved book records. Return an empty list if no file exists yet."""
    # A missing file means this is a new catalogue, so start with no books.
    if not file_path.exists():
        return []
    try:
        # Read the JSON text and check that it has the list format we expect.
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("The catalogue must contain a list of books.")
        return data
    except (json.JSONDecodeError, OSError, ValueError) as error:
        # Keep the app running if the saved file cannot be read.
        print(f"Warning: catalogue could not be loaded ({error}).")
        return []


def save_books(books, file_path=DATA_FILE):
    """Save all book records as readable JSON."""
    # Indentation makes the saved file easier for a person to read.
    with file_path.open("w", encoding="utf-8") as file:
        json.dump(books, file, indent=4, ensure_ascii=False)


def find_book(books, book_id):
    """Find and return one book by its unique ID, or None if it is missing."""
    # casefold lets IDs match without caring about upper or lower case.
    for book in books:
        if book["book_id"].casefold() == book_id.strip().casefold():
            return book
    return None


def add_book(books, title, author, book_id):
    """Add a new available book; reject missing details and duplicate IDs."""
    # Remove extra spaces before checking or storing the details.
    title, author, book_id = title.strip(), author.strip(), book_id.strip()
    if not title or not author or not book_id:
        return False, "Title, author and book ID are required."
    if find_book(books, book_id):
        return False, "A book with this ID already exists."
    # New books start available and have no lending details yet.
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
    # Check the ID and current status before changing the book record.
    book = find_book(books, book_id)
    if book is None:
        return False, "Book ID was not found."
    if book["status"] == "lent":
        return False, "This book is already lent out."
    borrower = borrower.strip()
    if not borrower:
        return False, "Borrower name is required."
    # Use today's date unless a date was supplied (useful for testing).
    book["borrower"] = borrower
    book["lending_date"] = lending_date or date.today().isoformat()
    book["status"] = "lent"
    return True, "Book lent successfully."


def return_book(books, book_id):
    """Mark a lent book as available and clear its current borrower details."""
    # Only a book that is currently lent can be returned.
    book = find_book(books, book_id)
    if book is None:
        return False, "Book ID was not found."
    if book["status"] != "lent":
        return False, "This book is not currently lent out."
    # Clear the old loan details so the book is ready to lend again.
    book["status"] = "available"
    book["borrower"] = None
    book["lending_date"] = None
    return True, "Book returned successfully."


def count_lent_books(books):
    """Return the number of records whose current status is lent."""
    # Count each record marked as lent.
    return sum(1 for book in books if book["status"] == "lent")


def display_books(books, lent_only=False):
    """Print either the full catalogue or only the books currently lent out."""
    # Make a separate list so filtering does not change the catalogue itself.
    selected = [book for book in books
                if not lent_only or book["status"] == "lent"]
    if not selected:
        print("No matching books found.")
        return
    print("\n" + "-" * 78)
    print(f"{'ID':<12} {'TITLE':<23} {'AUTHOR':<18} {'STATUS':<11} BORROWER")
    print("-" * 78)
    # Print each book in columns, then show its date if it is lent out.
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
    # Search without case differences and ignore spaces around the query.
    term = search_term.strip().casefold()
    if not term:
        return []
    return [book for book in books
            if term in book["title"].casefold()
            or term in book["author"].casefold()]


def get_menu_choice():
    """Display the menu and safely return the user's selection."""
    # Keep menu display in one function so it can be reused each time.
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
    # Load existing records once, then show the menu until exit is chosen.
    books = load_books(file_path)
    while True:
        choice = get_menu_choice()
        if choice == "1":
            # Ask for the book details and save only if adding worked.
            title = input("Book title: ")
            author = input("Author: ")
            book_id = input("Unique book ID / ISBN: ")
            success, message = add_book(books, title, author, book_id)
            print(message)
            if success:
                save_books(books, file_path)
        elif choice == "2":
            # Lend a book by ID, then save the updated catalogue.
            book_id = input("Book ID to lend: ")
            borrower = input("Borrower name: ")
            success, message = lend_book(books, book_id, borrower)
            print(message)
            if success:
                save_books(books, file_path)
        elif choice == "3":
            # Return a book by ID, then save the updated catalogue.
            book_id = input("Book ID to return: ")
            success, message = return_book(books, book_id)
            print(message)
            if success:
                save_books(books, file_path)
        elif choice == "4":
            # Show every book in the catalogue.
            display_books(books)
        elif choice == "5":
            # Show only books whose current status is lent.
            display_books(books, lent_only=True)
        elif choice == "6":
            # Search the title and author fields using the entered text.
            results = search_books(books, input("Enter title or author: "))
            display_books(results)
        elif choice == "7":
            # Work out available books by subtracting lent books from total.
            print(f"Total books: {len(books)}")
            print(f"Currently lent: {count_lent_books(books)}")
            print(f"Currently available: {len(books) - count_lent_books(books)}")
        elif choice == "8":
            # Save one last time before closing the program.
            save_books(books, file_path)
            print("Catalogue saved. Goodbye.")
            break
        else:
            # Any other input is not one of the menu options.
            print("Invalid option. Please choose a number from 1 to 8.")


if __name__ == "__main__":
    # Run the menu only when this file is started directly.
    run_tracker()
