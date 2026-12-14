# Book Lending Tracker

A simple command-line program for keeping track of a small book collection. You can add books, lend them to readers, record returns, search the catalogue, and check how many books are currently lent out.

## Features

- Add books with a title, author, and unique book ID or ISBN.
- Lend an available book and record the borrower's name and lending date.
- Return a lent book and make it available again.
- View the full catalogue or only books that are currently lent out.
- Search by title or author. Searches ignore letter case.
- See a summary of total, lent, and available books.
- Save the catalogue in a JSON file so it is available after the program closes.

## Requirements

Python 3 is required. The program uses Python's standard library, so no extra packages need to be installed.

## Run the program

Open a terminal in the project folder and run:

```bash
python3 tracker.py
```

Choose an option from the menu and follow the prompts. Each book needs a title, author, and unique ID. When lending a book, enter its ID and the borrower's name. The program uses the current date as the lending date.

## Saved catalogue

The program creates `books.json` in the same folder as `tracker.py` when it saves the catalogue. Each book record stores its title, author, ID, status, borrower, and lending date. For an available book, borrower and lending date are empty (`null`). You can remove `books.json` to start with an empty catalogue, but this deletes the saved records.

## Run the tests

Run the unit and menu tests from the project folder with:

```bash
python3 -m unittest -v
```

The unit tests check the book operations and JSON saving/loading. The menu tests check the behaviour a user sees when using the application.
