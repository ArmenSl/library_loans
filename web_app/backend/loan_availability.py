"""Copy availability of a Book.

``Book.copiesAvailable`` is the number of copies of a title that are on the
shelf. A loan takes one copy off the shelf; returning the book (recording a
return date) or deleting the loan puts it back.

Every path that creates, changes or removes a loan goes through these
helpers, so the count can never drift from the loans that are actually out.
They live in their own module because the book routes can move a loan from
one title to another as well: the copy has to follow the loan.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from sql_alchemy import Book, Loan


def count_outstanding_loans(database: Session, book_id: int) -> int:
    """How many copies of a title are out on loan (loans without a return date)."""
    return (
        database.query(Loan)
        .filter(
            Loan.book_id == book_id,
            Loan.returnDate.is_(None),
        )
        .count()
    )


def loan_holds_a_copy(db_loan) -> bool:
    """Whether this loan currently has a copy of the book out on loan.

    A loan that has been returned (``returnDate`` set) no longer holds one.
    """
    return db_loan.returnDate is None


def reserve_copy(database: Session, book: Book) -> None:
    """Take one copy of ``book`` off the shelf for a loan."""
    if book.copiesAvailable < 1:
        raise HTTPException(
            status_code=409,
            detail=(
                f'No copy of "{book.title}" is available '
                f"(copies available: {book.copiesAvailable})."
            ),
        )
    book.copiesAvailable = book.copiesAvailable - 1


def release_copy(database: Session, book: Book) -> None:
    """Put one copy of ``book`` back on the shelf."""
    book.copiesAvailable = book.copiesAvailable + 1


def move_loan_to_book(database: Session, db_loan, new_book: Book) -> None:
    """Point an existing loan at another title, moving its copy with it.

    A loan that is out on loan keeps one copy out: the old title gets its copy
    back and the new title loses one. A loan that has already been returned
    holds no copy, so nothing moves.
    """
    old_book = database.query(Book).filter(Book.id == db_loan.book_id).first()
    if old_book is None or old_book.id == new_book.id:
        return
    if loan_holds_a_copy(db_loan):
        release_copy(database, old_book)
        reserve_copy(database, new_book)
    db_loan.book_id = new_book.id
