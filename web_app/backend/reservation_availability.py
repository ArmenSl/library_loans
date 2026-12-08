"""Reservations and the copies they hold.

A member reserves a title: the reservation waits ("pending"), is handed over
("fulfilled") or is given up ("cancelled"). While it waits it holds one copy of
the title, so a title cannot be reserved beyond the copies the library has.

Every path that creates, changes or removes a reservation goes through these
helpers, so the copy count can never drift from the reservations that are
actually waiting for a title. They live in their own module because the loan
routes reach them too: when a member collects a reserved title, the reservation
is fulfilled and the copy it held goes on loan instead.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from sql_alchemy import Book, Reservation
from loan_availability import count_outstanding_loans

# The state of a reservation that is still waiting for its title.
PENDING = "pending"
# The state of a reservation whose title was handed over.
FULFILLED = "fulfilled"
# The state of a reservation that was given up.
CANCELLED = "cancelled"


def count_pending_reservations(database: Session, book_id: int) -> int:
    """How many copies of a title are held by reservations waiting for it."""
    return (
        database.query(Reservation)
        .filter(
            Reservation.book_id == book_id,
            Reservation.status == PENDING,
        )
        .count()
    )


def member_has_pending_reservation(
    database: Session, member_id: int, book_id: int, exclude_id: int | None = None
) -> bool:
    """Whether this member already waits for this title.

    A member holds one reservation per title: asking twice for the same
    title is refused, the existing reservation is the one that counts.
    """
    query = database.query(Reservation).filter(
        Reservation.member_id == member_id,
        Reservation.book_id == book_id,
        Reservation.status == PENDING,
    )
    if exclude_id is not None:
        query = query.filter(Reservation.id != exclude_id)
    return query.first() is not None


def reservation_holds_a_copy(db_reservation) -> bool:
    """Whether this reservation currently holds a copy of its title.

    A fulfilled or cancelled reservation holds none: the title is on loan, or
    the member gave the reservation up.
    """
    return db_reservation.status == PENDING


def hold_copy(database: Session, book: Book) -> None:
    """Take one copy of ``book`` off the shelf for a waiting reservation."""
    if book.copiesAvailable < 1:
        raise HTTPException(
            status_code=409,
            detail=(
                f'No copy of "{book.title}" is available '
                f"(copies available: {book.copiesAvailable})."
            ),
        )
    book.copiesAvailable = book.copiesAvailable - 1


def release_held_copy(database: Session, book: Book) -> None:
    """Put the copy a reservation held back on the shelf."""
    book.copiesAvailable = book.copiesAvailable + 1


def check_reservation_is_allowed(
    database: Session, book: Book, member_id: int, exclude_id: int | None = None
) -> None:
    """Refuse a reservation the library cannot honour (409).

    A member waits for a title once, and a title is reserved only as far as
    its copies allow.
    """
    if member_has_pending_reservation(database, member_id, book.id, exclude_id):
        raise HTTPException(
            status_code=409,
            detail=(
                f"This member already has a pending reservation for "
                f'"{book.title}".'
            ),
        )
    # The copies the library owns are the ones still on the shelf plus the ones
    # already spoken for: out on loan, or held by a waiting reservation. The
    # copies a reservation holds are off the shelf, so they are counted as
    # spoken for rather than as free ones.
    waiting = count_pending_reservations(database, book.id)
    on_loan = count_outstanding_loans(database, book.id)
    if exclude_id is not None:
        # The reservation being changed is not an extra copy on top of the
        # ones already waiting for this title.
        waiting = max(waiting - 1, 0)
    total_copies = book.copiesAvailable + on_loan + waiting
    # This reservation takes one more copy, so the copies spoken for may not
    # reach the number the library owns.
    if waiting + on_loan + 1 > total_copies:
        raise HTTPException(
            status_code=409,
            detail=(
                f'All copies of "{book.title}" are already reserved '
                f"(copies available: {book.copiesAvailable})."
            ),
        )


def find_pending_reservation(database: Session, book_id: int, member_id: int) -> Reservation | None:
    """The reservation this member is waiting on for this title, if any."""
    return (
        database.query(Reservation)
        .filter(
            Reservation.book_id == book_id,
            Reservation.member_id == member_id,
            Reservation.status == PENDING,
        )
        .order_by(Reservation.reservationDate, Reservation.id)
        .first()
    )


def fulfil_reservation(database: Session, book_id: int, member_id: int) -> int:
    """Mark the waiting reservation of this member for this title fulfilled.

    The copy the reservation held goes on loan with the member: the title
    leaves the shelf for them now, so the shelf count does not change.
    """
    db_reservation = (
        database.query(Reservation)
        .filter(
            Reservation.book_id == book_id,
            Reservation.member_id == member_id,
            Reservation.status == PENDING,
        )
        .order_by(Reservation.reservationDate, Reservation.id)
        .first()
    )
    if db_reservation is None:
        return 0
    db_reservation.status = FULFILLED
    database.flush()
    return db_reservation.id


def cancel_reservation(database: Session, db_reservation) -> None:
    """Give a reservation up: it stops waiting and gives its copy back."""
    if reservation_holds_a_copy(db_reservation):
        db_book = database.query(Book).filter(Book.id == db_reservation.book_id).first()
        if db_book is not None:
            release_held_copy(database, db_book)
    db_reservation.status = CANCELLED
    database.flush()
