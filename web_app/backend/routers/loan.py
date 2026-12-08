import logging
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from pydantic_classes import *
from sql_alchemy import *
from database import get_db, integrity_error_detail
from auth import require_librarian
from loan_availability import loan_holds_a_copy, release_copy, reserve_copy
from member_loan_quota import (
    MAX_OUTSTANDING_LOANS,
    check_member_loan_quota,
    count_member_outstanding_loans,
    remaining_loan_quota,
)
from reservation_availability import find_pending_reservation, fulfil_reservation
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


def loan_with_links(db_loan) -> dict:
    """The loan with the member and book it links to, as a plain dictionary.

    The linked records travel with the loan so a reader (and the table's
    lookup columns) see which member borrowed which title without a second
    request.
    """
    item_dict = db_loan.__dict__.copy()
    item_dict.pop('_sa_instance_state', None)
    if db_loan.book:
        related_dict = db_loan.book.__dict__.copy()
        related_dict.pop('_sa_instance_state', None)
        item_dict['book'] = related_dict
    else:
        item_dict['book'] = None
    if db_loan.member:
        related_dict = db_loan.member.__dict__.copy()
        related_dict.pop('_sa_instance_state', None)
        item_dict['member'] = related_dict
    else:
        item_dict['member'] = None
    return item_dict


@router.get("/loan/", response_model=None, tags=["Loan"])
def get_all_loan(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Loan)
        query = query.options(joinedload(Loan.book))
        query = query.options(joinedload(Loan.member))
        loan_list = query.all()

        # Serialize with relationships included
        result = []
        for db_loan in loan_list:
            item_dict = db_loan.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if db_loan.book:
                related_obj = db_loan.book
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['book'] = related_dict
            else:
                item_dict['book'] = None
            if db_loan.member:
                related_obj = db_loan.member
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['member'] = related_dict
            else:
                item_dict['member'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Loan).all()


@router.get("/loan/count/", response_model=None, tags=["Loan"])
def get_count_loan(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Loan entities"""
    count = database.query(Loan).count()
    return {"count": count}


@router.get("/loan/paginated/", response_model=None, tags=["Loan"])
def get_paginated_loan(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Loan entities"""
    total = database.query(Loan).count()
    loan_list = database.query(Loan).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": loan_list
    }


@router.get("/loan/{loan_id}/", response_model=None, tags=["Loan"])
async def get_loan(loan_id: int, database: Session = Depends(get_db)) -> Loan:
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    # The linked member and book travel with the loan, so a reader sees which
    # member borrowed which title without a second request.
    response_data = {
        "loan": loan_with_links(db_loan),
}
    return response_data



@router.post("/loan/", response_model=None, tags=["Loan"])
async def create_loan(loan_data: LoanCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Loan:

    if loan_data.book is not None:
        related_book = database.query(Book).filter(Book.id == loan_data.book).first()
        if not related_book:
            raise HTTPException(status_code=400, detail="Book not found")
    else:
        raise HTTPException(status_code=400, detail="Book ID is required")
    if loan_data.member is not None:
        related_member = database.query(Member).filter(Member.id == loan_data.member).first()
        if not related_member:
            raise HTTPException(status_code=400, detail="Member not found")
    else:
        raise HTTPException(status_code=400, detail="Member ID is required")

    # A member may have at most MAX_OUTSTANDING_LOANS loans out at the same
    # time. A loan that is already returned holds no copy, so it costs neither
    # availability nor quota.
    if loan_data.returnDate is None:
        check_member_loan_quota(database, related_member, adding_outstanding=True)

    # A loan that is already returned holds no copy, so it costs no availability.
    # A member who was waiting for this title collects it here: the copy the
    # reservation held leaves the shelf with them, so it is not taken twice.
    waiting = find_pending_reservation(database, related_book.id, related_member.id)
    if waiting is not None:
        fulfil_reservation(database, related_book.id, related_member.id)
    elif loan_data.returnDate is None:
        reserve_copy(database, related_book)

    db_loan = Loan(
        dueDate=loan_data.dueDate,        loanDate=loan_data.loanDate,        returnDate=loan_data.returnDate,        book_id=loan_data.book,        member_id=loan_data.member        )

    database.add(db_loan)
    database.flush()
    database.refresh(db_loan)




    database.commit()
    database.refresh(db_loan)
    return loan_with_links(db_loan)


@router.post("/loan/bulk/", response_model=None, tags=["Loan"])
async def bulk_create_loan(items: list[LoanCreate], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Create multiple Loan entities at once"""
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
            if not related_book:
                raise ValueError(f"Book with id {item_data.book} not found")
            related_member = database.query(Member).filter(Member.id == item_data.member).first()
            if not related_member:
                raise ValueError(f"Member with id {item_data.member} not found")

            if item_data.returnDate is None:
                # The same limit as a single loan: a member may have at most
                # MAX_OUTSTANDING_LOANS loans out at the same time.
                check_member_loan_quota(database, related_member, adding_outstanding=True)
                # A member who was waiting for this title collects it here: the
                # copy the reservation held leaves the shelf with them, so it
                # is not taken twice.
                waiting = find_pending_reservation(database, related_book.id, related_member.id)
                if waiting is not None:
                    fulfil_reservation(database, related_book.id, related_member.id)
                else:
                    reserve_copy(database, related_book)

            db_loan = Loan(
                dueDate=item_data.dueDate,                loanDate=item_data.loanDate,                returnDate=item_data.returnDate,                book_id=item_data.book,                member_id=item_data.member            )
            database.add(db_loan)
            database.flush()  # Get ID without committing
            created_items.append(db_loan.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except HTTPException as e:
            errors.append({"index": idx, "error": e.detail})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Loan failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Loan entities"
    }


@router.delete("/loan/bulk/", response_model=None, tags=["Loan"])
async def bulk_delete_loan(ids: list[int], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Delete multiple Loan entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_loan = database.query(Loan).filter(Loan.id == item_id).first()
        if db_loan:
            conflict = loan_delete_conflict(db_loan)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Loan " + str(item_id) + ": " + conflict)
            # The loan goes away, so its copy goes back on the shelf.
            if loan_holds_a_copy(db_loan):
                db_book = database.query(Book).filter(Book.id == db_loan.book_id).first()
                if db_book is not None:
                    release_copy(database, db_book)
            database.delete(db_loan)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Loan entities"
    }

@router.put("/loan/{loan_id}/", response_model=None, tags=["Loan"])
async def update_loan(loan_id: int, loan_data: LoanCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Loan:
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    # The book and member the loan points at, before and after the change.
    old_book = database.query(Book).filter(Book.id == db_loan.book_id).first()
    held_copy = loan_holds_a_copy(db_loan)
    new_book_id = db_loan.book_id
    if loan_data.book is not None:
        related_book = database.query(Book).filter(Book.id == loan_data.book).first()
        if not related_book:
            raise HTTPException(status_code=400, detail="Book not found")
        new_book = related_book
        new_book_id = loan_data.book
    else:
        new_book = old_book
    if loan_data.member is not None:
        related_member = database.query(Member).filter(Member.id == loan_data.member).first()
        if not related_member:
            raise HTTPException(status_code=400, detail="Member not found")
    else:
        raise HTTPException(status_code=400, detail="Member ID is required")

    # Was the copy out on loan, and is it still out after the change?
    holds_copy_after = loan_data.returnDate is None
    book_changed = new_book_id != db_loan.book_id

    # The member may have at most MAX_OUTSTANDING_LOANS loans out at the same
    # time. The loan being edited is left out of its own count, so a member at
    # the limit can still have this loan returned, or moved to another member.
    if holds_copy_after:
        check_member_loan_quota(
            database,
            related_member,
            exclude_loan_id=db_loan.id,
            adding_outstanding=True,
        )

    if book_changed:
        # The copy follows the loan: give the old title its copy back and take
        # one off the new title.
        if held_copy and old_book is not None:
            release_copy(database, old_book)
        if holds_copy_after:
            reserve_copy(database, new_book)
    elif held_copy and not holds_copy_after:
        # The book came back: its copy goes back on the shelf.
        release_copy(database, old_book)
    elif not held_copy and holds_copy_after:
        # The return was undone: the copy goes out again.
        reserve_copy(database, old_book)

    setattr(db_loan, 'dueDate', loan_data.dueDate)
    setattr(db_loan, 'loanDate', loan_data.loanDate)
    setattr(db_loan, 'returnDate', loan_data.returnDate)
    setattr(db_loan, 'book_id', new_book_id)
    setattr(db_loan, 'member_id', loan_data.member)
    database.commit()
    database.refresh(db_loan)

    return loan_with_links(db_loan)


def loan_delete_conflict(db_loan, deleting=None, wholes=()):
    """Why this Loan cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_loan)
        deleting = [db_loan] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/loan/{loan_id}/", response_model=None, tags=["Loan"])
async def delete_loan(loan_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)):
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    conflict = loan_delete_conflict(db_loan)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Loan " + str(loan_id) + ": " + conflict)
    # The loan goes away, so its copy goes back on the shelf.
    if loan_holds_a_copy(db_loan):
        db_book = database.query(Book).filter(Book.id == db_loan.book_id).first()
        if db_book is not None:
            release_copy(database, db_book)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_loan = {
        attr.key: getattr(db_loan, attr.key)
        for attr in db_loan.__mapper__.column_attrs
    }
    database.delete(db_loan)
    database.commit()
    return deleted_loan


@router.post("/loan/{loan_id}/return/", response_model=None, tags=["Loan"])
async def return_loan(loan_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Loan:
    """Record a return: the copy goes back on the shelf and the loan is closed."""
    db_loan = database.query(Loan).filter(Loan.id == loan_id).first()
    if db_loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    if db_loan.returnDate is not None:
        raise HTTPException(
            status_code=409,
            detail="This loan has already been returned.",
        )
    # The copy the loan held goes back on the shelf of its title.
    db_book = database.query(Book).filter(Book.id == db_loan.book_id).first()
    if db_book is not None:
        release_copy(database, db_book)
    # The return date is today, and never before the loan date.
    today = date.today()
    db_loan.returnDate = today if today >= db_loan.loanDate else db_loan.loanDate
    database.commit()
    database.refresh(db_loan)
    return loan_with_links(db_loan)


@router.get("/member/{member_id}/loan-quota/", response_model=None, tags=["Loan"])
async def get_member_loan_quota(member_id: int, database: Session = Depends(get_db)) -> dict:
    """How many loans this member has out, and how many they may still take."""
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    outstanding = count_member_outstanding_loans(database, db_member.id)
    return {
        "member_id": db_member.id,
        "outstanding_loans": outstanding,
        "max_outstanding_loans": MAX_OUTSTANDING_LOANS,
        "remaining_quota": remaining_loan_quota(database, db_member.id),
    }



