import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from pydantic_classes import *
from sql_alchemy import *
from database import get_db, integrity_error_detail
from auth import require_librarian
from reservation_availability import (
    CANCELLED,
    FULFILLED,
    PENDING,
    cancel_reservation,
    check_reservation_is_allowed,
    count_pending_reservations,
    fulfil_reservation,
    hold_copy,
    member_has_pending_reservation,
    release_held_copy,
    reservation_holds_a_copy,
)
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


def reservation_with_links(db_reservation) -> dict:
    """The reservation with the member and book it links to, as a plain dictionary.

    The linked records travel with the reservation so a reader (and the
    table's lookup columns) see which member waits for which title without a
    second request.
    """
    item_dict = db_reservation.__dict__.copy()
    item_dict.pop('_sa_instance_state', None)
    if db_reservation.book:
        related_dict = db_reservation.book.__dict__.copy()
        related_dict.pop('_sa_instance_state', None)
        item_dict['book'] = related_dict
    else:
        item_dict['book'] = None
    if db_reservation.member:
        related_dict = db_reservation.member.__dict__.copy()
        related_dict.pop('_sa_instance_state', None)
        item_dict['member'] = related_dict
    else:
        item_dict['member'] = None
    return item_dict


@router.get("/reservation/", response_model=None, tags=["Reservation"])
def get_all_reservation(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Reservation)
        query = query.options(joinedload(Reservation.book))
        query = query.options(joinedload(Reservation.member))
        reservation_list = query.all()

        # Serialize with relationships included
        result = []
        for db_reservation in reservation_list:
            result.append(reservation_with_links(db_reservation))
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Reservation).all()


@router.get("/reservation/count/", response_model=None, tags=["Reservation"])
def get_count_reservation(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Reservation entities"""
    count = database.query(Reservation).count()
    return {"count": count}


@router.get("/reservation/pending/count/", response_model=None, tags=["Reservation"])
def get_pending_reservation_count(database: Session = Depends(get_db)) -> dict:
    """How many reservations are still waiting for their title."""
    count = (
        database.query(Reservation)
        .filter(Reservation.status == PENDING)
        .count()
    )
    return {"count": count}


@router.get("/reservation/paginated/", response_model=None, tags=["Reservation"])
def get_paginated_reservation(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Reservation entities"""
    total = database.query(Reservation).count()
    reservation_list = database.query(Reservation).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": reservation_list
    }


@router.get("/reservation/search/", response_model=None, tags=["Reservation"])
def search_reservation(
    status: str | None = None,
    book: int | None = None,
    member: int | None = None,
    reservationDate: str | None = None,
    database: Session = Depends(get_db),
) -> list:
    """Search the reservations by state, title, member or reservation date.

    Every filter is optional and they combine: a pending reservation of one
    member for one title is found by giving all three.
    """
    query = database.query(Reservation)
    if status is not None and str(status).strip():
        wanted = str(status).strip()
        if wanted not in (PENDING, FULFILLED, CANCELLED):
            raise HTTPException(
                status_code=422,
                detail="status must be one of: " + ", ".join((PENDING, FULFILLED, CANCELLED)),
            )
        query = query.filter(Reservation.status == wanted)
    if book is not None:
        query = query.filter(Reservation.book_id == book)
    if member is not None:
        query = query.filter(Reservation.member_id == member)
    if reservationDate is not None and str(reservationDate).strip():
        query = query.filter(Reservation.reservationDate == str(reservationDate).strip())
    return query.order_by(Reservation.reservationDate, Reservation.id).all()


@router.get("/reservation/{reservation_id}/", response_model=None, tags=["Reservation"])
async def get_reservation(reservation_id: int, database: Session = Depends(get_db)) -> Reservation:
    db_reservation = database.query(Reservation).filter(Reservation.id == reservation_id).first()
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")

    # The linked member and book travel with the reservation, so a reader sees
    # which member waits for which title without a second request.
    response_data = {
        "reservation": reservation_with_links(db_reservation),
}
    return response_data



@router.post("/reservation/", response_model=None, tags=["Reservation"])
async def create_reservation(reservation_data: ReservationCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Reservation:

    if reservation_data.book is not None:
        related_book = database.query(Book).filter(Book.id == reservation_data.book).first()
        if not related_book:
            raise HTTPException(status_code=400, detail="Book not found")
    else:
        raise HTTPException(status_code=400, detail="Book ID is required")
    if reservation_data.member is not None:
        related_member = database.query(Member).filter(Member.id == reservation_data.member).first()
        if not related_member:
            raise HTTPException(status_code=400, detail="Member not found")
    else:
        raise HTTPException(status_code=400, detail="Member ID is required")

    # A member waits for a title once, and a title is reserved only as far as
    # its copies allow.
    check_reservation_is_allowed(database, related_book, reservation_data.member)

    db_reservation = Reservation(
        reservationDate=reservation_data.reservationDate,        status=reservation_data.status.name,        book_id=reservation_data.book,        member_id=reservation_data.member        )

    # A waiting reservation holds one copy of the title: it leaves the shelf
    # until the member collects it.
    if db_reservation.status == PENDING:
        hold_copy(database, related_book)

    database.add(db_reservation)
    database.flush()
    database.refresh(db_reservation)



 

    database.commit()
    database.refresh(db_reservation)
    return reservation_with_links(db_reservation)


@router.post("/reservation/bulk/", response_model=None, tags=["Reservation"])
async def bulk_create_reservation(items: list[ReservationCreate], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Create multiple Reservation entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.book:
                raise ValueError("Book ID is required")
            if not item_data.member:
                raise ValueError("Member ID is required")

            related_book = database.query(Book).filter(Book.id == item_data.book).first()
            if related_book is None:
                raise ValueError(f"Book with id {item_data.book} not found")
            related_member = database.query(Member).filter(Member.id == item_data.member).first()
            if related_member is None:
                raise ValueError(f"Member with id {item_data.member} not found")

            check_reservation_is_allowed(database, related_book, item_data.member)

            db_reservation = Reservation(
                reservationDate=item_data.reservationDate,                status=item_data.status.name,                book_id=item_data.book,                member_id=item_data.member            )
            if db_reservation.status == PENDING:
                hold_copy(database, related_book)
            database.add(db_reservation)
            database.flush()  # Get ID without committing
            created_items.append(db_reservation.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except HTTPException as e:
            errors.append({"index": idx, "error": e.detail})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Reservation failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Reservation entities"
    }


@router.delete("/reservation/bulk/", response_model=None, tags=["Reservation"])
async def bulk_delete_reservation(ids: list[int], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Delete multiple Reservation entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_reservation = database.query(Reservation).filter(Reservation.id == item_id).first()
        if db_reservation:
            conflict = reservation_delete_conflict(db_reservation)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Reservation " + str(item_id) + ": " + conflict)
            # The reservation goes away, so the copy it held goes back on the shelf.
            if reservation_holds_a_copy(db_reservation):
                db_book = database.query(Book).filter(Book.id == db_reservation.book_id).first()
                if db_book is not None:
                    release_held_copy(database, db_book)
            database.delete(db_reservation)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Reservation entities"
    }

@router.put("/reservation/{reservation_id}/", response_model=None, tags=["Reservation"])
async def update_reservation(reservation_id: int, reservation_data: ReservationCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Reservation:
    db_reservation = database.query(Reservation).filter(Reservation.id == reservation_id).first()
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")

    # The title and member the reservation points at, before and after the change.
    old_book = database.query(Book).filter(Book.id == db_reservation.book_id).first()
    held_copy = reservation_holds_a_copy(db_reservation)
    old_status = db_reservation.status
    new_status = reservation_data.status.name
    new_book_id = db_reservation.book_id
    if reservation_data.book is not None:
        related_book = database.query(Book).filter(Book.id == reservation_data.book).first()
        if not related_book:
            raise HTTPException(status_code=400, detail="Book not found")
        new_book = related_book
        new_book_id = reservation_data.book
    else:
        new_book = old_book
    if reservation_data.member is not None:
        related_member = database.query(Member).filter(Member.id == reservation_data.member).first()
        if not related_member:
            raise HTTPException(status_code=400, detail="Member not found")
    else:
        raise HTTPException(status_code=400, detail="Member ID is required")

    # The copy follows the reservation: it holds one while it waits.
    if held_copy and old_status != new_status:
        if old_book is not None:
            release_held_copy(database, old_book)
        held_copy = False
    if new_status == PENDING and not held_copy:
        if new_book is None:
            raise HTTPException(status_code=400, detail="Book not found")
        # A member waits for a title once, and a title is reserved only as
        # far as its copies allow.
        check_reservation_is_allowed(database, new_book, reservation_data.member, exclude_id=db_reservation.id)
        hold_copy(database, new_book)
        held_copy = True
    elif held_copy and new_book_id != db_reservation.book_id:
        # The reservation moves to another title: the copy moves with it.
        if old_book is not None:
            release_held_copy(database, old_book)
        check_reservation_is_allowed(database, new_book, reservation_data.member, exclude_id=db_reservation.id)
        hold_copy(database, new_book)

    setattr(db_reservation, 'reservationDate', reservation_data.reservationDate)
    setattr(db_reservation, 'status', new_status)
    if reservation_data.book is not None:
        setattr(db_reservation, 'book_id', reservation_data.book)
    if reservation_data.member is not None:
        setattr(db_reservation, 'member_id', reservation_data.member)
    database.commit()
    database.refresh(db_reservation)

    return reservation_with_links(db_reservation)


def reservation_delete_conflict(db_reservation, deleting=None, wholes=()):
    """Why this Reservation cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_reservation)
        deleting = [db_reservation] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/reservation/{reservation_id}/", response_model=None, tags=["Reservation"])
async def delete_reservation(reservation_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)):
    db_reservation = database.query(Reservation).filter(Reservation.id == reservation_id).first()
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    conflict = reservation_delete_conflict(db_reservation)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Reservation " + str(reservation_id) + ": " + conflict)
    # The reservation goes away, so the copy it held goes back on the shelf.
    if reservation_holds_a_copy(db_reservation):
        db_book = database.query(Book).filter(Book.id == db_reservation.book_id).first()
        if db_book is not None:
            release_held_copy(database, db_book)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_reservation = {
        attr.key: getattr(db_reservation, attr.key)
        for attr in db_reservation.__mapper__.column_attrs
    }
    database.delete(db_reservation)
    database.commit()
    return deleted_reservation


@router.post("/reservation/{reservation_id}/cancel/", response_model=None, tags=["Reservation"])
async def cancel_pending_reservation(reservation_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Reservation:
    """Give a reservation up: it stops waiting and its copy goes back on the shelf."""
    db_reservation = database.query(Reservation).filter(Reservation.id == reservation_id).first()
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    if db_reservation.status == FULFILLED:
        raise HTTPException(
            status_code=409,
            detail="A fulfilled reservation cannot be cancelled: the title is already on loan.",
        )
    if db_reservation.status == CANCELLED:
        raise HTTPException(
            status_code=409,
            detail="This reservation is already cancelled.",
        )
    cancel_reservation(database, db_reservation)
    database.commit()
    database.refresh(db_reservation)
    return reservation_with_links(db_reservation)


@router.get("/book/{book_id}/reservation/", response_model=None, tags=["Reservation"])
def get_book_reservations(book_id: int, database: Session = Depends(get_db)) -> dict:
    """The reservations of one title."""
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    reservation_list = (
        database.query(Reservation)
        .filter(Reservation.book_id == book_id)
        .order_by(Reservation.reservationDate, Reservation.id)
        .all()
    )
    return {
        "book_id": book_id,
        "reservation_count": len(reservation_list),
        "reservation": [reservation_with_links(item) for item in reservation_list],
    }
