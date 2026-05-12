import pytest
from playwright.sync_api import Page, expect
import re

# --- Test Configuration ---
BASE_URL = "http://localhost:55008"

# --- Test Data ---
# A book that is likely present in the initial state, used for deletion.
# To make the test more robust, we will first add it, then delete it.
BOOK_TO_DELETE = {"title": "Clean Code", "author": "Robert C. Martin"}

# A new book to be added during the test.
NEW_BOOK = {"title": "The Pragmatic Programmer", "author": "Andrew Hunt"}

# A book to be found. We will add it first to ensure it exists.
BOOK_TO_FIND = {"title": "Designing Data-Intensive Applications", "author": "Martin Kleppmann"}

# A book that should not exist in the library.
NON_EXISTENT_BOOK = {"title": "The Mythical Man-Month", "author": "Fred Brooks"}


# --- Fixtures ---
@pytest.fixture(scope="function", autouse=True)
def go_to_page(page: Page):
    """
    A pytest fixture that navigates to the application's base URL
    before each test function is executed. It waits for a stable element
    (the main heading) to be visible, ensuring the page is ready for interaction.
    This avoids flaky tests caused by asserting on dynamic initial content.
    """
    page.goto(BASE_URL)
    # Wait for a static, reliable element to ensure the page is loaded.
    expect(page.get_by_role("heading", name="Library Management")).to_be_visible()


# --- Test Cases ---

def test_add_book_functionality(page: Page):
    """
    Tests if a user can add a new book to the library.
    It fills the title and author, clicks 'Add Book', and verifies
    the new book appears in the 'All Books' list.
    """
    # Locate input fields and the 'Add Book' button
    title_input = page.locator("#title")
    author_input = page.locator("#author")
    add_button = page.get_by_role("button", name="Add Book")
    book_list = page.locator("#bookList")

    # Fill in the new book's details
    title_input.fill(NEW_BOOK["title"])
    author_input.fill(NEW_BOOK["author"])

    # Click the 'Add Book' button
    add_button.click()

    # Verify that the new book appears in the list
    # We check for both title and author to be more specific
    expect(book_list).to_contain_text(NEW_BOOK["title"])
    expect(book_list).to_contain_text(NEW_BOOK["author"])


def test_delete_book_functionality(page: Page):
    """
    Tests if a user can delete an existing book.
    To ensure the test is self-contained and not reliant on initial state,
    it first adds a book, confirms its presence, and then deletes it.
    """
    # --- Setup: Add the book we intend to delete ---
    page.locator("#title").fill(BOOK_TO_DELETE["title"])
    page.locator("#author").fill(BOOK_TO_DELETE["author"])
    page.get_by_role("button", name="Add Book").click()
    book_list = page.locator("#bookList")
    # Verify the book was added before attempting to delete
    expect(book_list).to_contain_text(BOOK_TO_DELETE["title"])

    # --- Action: Delete the book ---
    delete_title_input = page.locator("#deleteTitle")
    delete_button = page.get_by_role("button", name="Delete")

    # Enter the title of the book to delete
    delete_title_input.fill(BOOK_TO_DELETE["title"])

    # Click the 'Delete' button
    delete_button.click()

    # --- Verification: Confirm the book is removed from the list ---
    expect(book_list).not_to_contain_text(BOOK_TO_DELETE["title"])


def test_find_existing_book(page: Page):
    """
    Tests if a user can find an existing book and see its details.
    This test first adds a book to ensure it exists, then searches for it
    and verifies the details are displayed correctly.
    """
    # --- Setup: Add a book to ensure it can be found ---
    page.locator("#title").fill(BOOK_TO_FIND["title"])
    page.locator("#author").fill(BOOK_TO_FIND["author"])
    page.get_by_role("button", name="Add Book").click()
    # Wait for the book list to update to prevent race conditions
    expect(page.locator("#bookList")).to_contain_text(BOOK_TO_FIND["title"])

    # --- Action: Find the book ---
    find_title_input = page.locator("#findTitle")
    find_button = page.get_by_role("button", name="Find")
    found_book_area = page.locator("#foundBook")

    # Enter the title of the book to find
    find_title_input.fill(BOOK_TO_FIND["title"])

    # Click the 'Find' button
    find_button.click()

    # --- Verification: Check that the book's details are displayed ---
    # The expected format is "Book{title='...', author='...'}"
    expected_text_title = f"title='{BOOK_TO_FIND['title']}'"
    expected_text_author = f"author='{BOOK_TO_FIND['author']}'"
    
    expect(found_book_area).to_contain_text(expected_text_title)
    expect(found_book_area).to_contain_text(expected_text_author)


def test_find_non_existent_book(page: Page):
    """
    Tests the application's behavior when searching for a book that does not exist.
    It verifies that a 'not found' message is displayed.
    """
    # Locate the find input field, 'Find' button, and result area
    find_title_input = page.locator("#findTitle")
    find_button = page.get_by_role("button", name="Find")
    found_book_area = page.locator("#foundBook")

    # Enter the title of a non-existent book
    find_title_input.fill(NON_EXISTENT_BOOK["title"])

    # Click the 'Find' button
    find_button.click()

    # Verify that the result area displays a 'not found' message.
    # Based on previous error logs, the expected message is "Book not found: ..."
    expect(found_book_area).to_contain_text(f"Book not found: {NON_EXISTENT_BOOK['title']}")