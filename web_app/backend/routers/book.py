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
from loan_availability import count_outstanding_loans, move_loan_to_book
from reservation_availability import count_pending_reservations
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/book/", response_model=None, tags=["Book"])
def get_all_book(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Book)
        book_list = query.all()

        # Serialize with relationships included
        result = []
        for db_book in book_list:
            item_dict = db_book.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_librarian_list = database.query(Librarian).join(managedbooks, Librarian.id == managedbooks.c["managers"]).filter(managedbooks.c["managedBooks"] == db_book.id).all()
            item_dict['managers'] = []
            for related_librarian_obj in related_librarian_list:
                related_librarian_dict = related_librarian_obj.__dict__.copy()
                related_librarian_dict.pop('_sa_instance_state', None)
                item_dict['managers'].append(related_librarian_dict)
            related_loan_list = database.query(Loan).filter(Loan.book_id == db_book.id).all()
            item_dict['loans'] = []
            for related_loan_obj in related_loan_list:
                related_loan_dict = related_loan_obj.__dict__.copy()
                related_loan_dict.pop('_sa_instance_state', None)
                item_dict['loans'].append(related_loan_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Book).all()


@router.get("/book/count/", response_model=None, tags=["Book"])
def get_count_book(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Book entities"""
    count = database.query(Book).count()
    return {"count": count}


@router.get("/book/paginated/", response_model=None, tags=["Book"])
def get_paginated_book(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Book entities"""
    total = database.query(Book).count()
    book_list = database.query(Book).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": book_list
        }

    result = []
    for db_book in book_list:
        related_librarian_ids = database.query(managedbooks.c["managers"]).filter(managedbooks.c["managedBooks"] == db_book.id).all()
        loans_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
        item_data = {
            "book": db_book,
            "librarian_ids": [x[0] for x in related_librarian_ids],
            "loans_ids": [x[0] for x in loans_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/book/search/", response_model=None, tags=["Book"])
def search_book(
    author: str = None,
    copiesAvailable: int = None,
    genre: str = None,
    ISBN: str = None,
    publicationYear: int = None,
    title: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Book entities by attributes"""
    query = database.query(Book)

    if author is not None:
        query = query.filter(Book.author.ilike(f"%{author}%"))
    if copiesAvailable is not None:
        query = query.filter(Book.copiesAvailable == copiesAvailable)
    if genre is not None:
        query = query.filter(Book.genre == genre)
    if ISBN is not None:
        query = query.filter(Book.ISBN.ilike(f"%{ISBN}%"))
    if publicationYear is not None:
        query = query.filter(Book.publicationYear == publicationYear)
    if title is not None:
        query = query.filter(Book.title.ilike(f"%{title}%"))

    results = query.all()
    return results


@router.get("/book/{book_id}/", response_model=None, tags=["Book"])
async def get_book(book_id: int, database: Session = Depends(get_db)) -> Book:
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    related_librarian_ids = database.query(managedbooks.c["managers"]).filter(managedbooks.c["managedBooks"] == db_book.id).all()
    loans_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
    response_data = {
        "book": db_book,
        "librarian_ids": [x[0] for x in related_librarian_ids],
        "loans_ids": [x[0] for x in loans_ids]}
    return response_data



@router.post("/book/", response_model=None, tags=["Book"])
async def create_book(book_data: BookCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Book:

    if book_data.managers:
        for id in book_data.managers:
            # Entity already validated before creation
            related_librarian = database.query(Librarian).filter(Librarian.id == id).first()
            if not related_librarian:
                raise HTTPException(status_code=404, detail=f"Librarian with ID {id} not found")

    db_book = Book(
        author=book_data.author,        copiesAvailable=book_data.copiesAvailable,        ISBN=book_data.ISBN,        publicationYear=book_data.publicationYear,        title=book_data.title,        genre=book_data.genre.value        )

    database.add(db_book)
    database.flush()
    database.refresh(db_book)

    if book_data.loans:
        # Validate that all Loan IDs exist
        for related_loan_id in book_data.loans:
            related_loan = database.query(Loan).filter(Loan.id == related_loan_id).first()
            if not related_loan:
                raise HTTPException(status_code=400, detail=f"Loan with id {related_loan_id} not found")

        # Update the related entities with the new foreign key
        # The loans move to this title, so their copies move with them.
        for related_loan_id in book_data.loans:
            attached_loan = database.query(Loan).filter(Loan.id == related_loan_id).first()
            move_loan_to_book(database, attached_loan, db_book)
        database.flush()


    if book_data.managers:
        for id in book_data.managers:
            # Entity already validated before creation
            related_librarian = database.query(Librarian).filter(Librarian.id == id).first()
            # Create the association
            association = managedbooks.insert().values(managedBooks=db_book.id, managers=related_librarian.id)
            database.execute(association)
            database.flush()


    related_librarian_ids = database.query(managedbooks.c["managers"]).filter(managedbooks.c["managedBooks"] == db_book.id).all()
    loans_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
    response_data = {
        "book": db_book,
        "librarian_ids": [x[0] for x in related_librarian_ids],
        "loans_ids": [x[0] for x in loans_ids]    }
    database.commit()
    database.refresh(db_book)
    return response_data


@router.post("/book/bulk/", response_model=None, tags=["Book"])
async def bulk_create_book(items: list[BookCreate], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Create multiple Book entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['managers', 'loans']):
        raise HTTPException(status_code=422, detail="Bulk creation of Book with relationships is not supported; use POST /book/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_book = Book(
                author=item_data.author,                copiesAvailable=item_data.copiesAvailable,                ISBN=item_data.ISBN,                publicationYear=item_data.publicationYear,                title=item_data.title,                genre=item_data.genre.value            )
            database.add(db_book)
            database.flush()  # Get ID without committing
            created_items.append(db_book.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Book failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Book entities"
    }


@router.delete("/book/bulk/", response_model=None, tags=["Book"])
async def bulk_delete_book(ids: list[int], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Delete multiple Book entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Book can violate required relationships and is not supported; use the individual DELETE /book/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_book = database.query(Book).filter(Book.id == item_id).first()
        if db_book:
            conflict = book_delete_conflict(db_book)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Book " + str(item_id) + ": " + conflict)
            database.delete(db_book)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Book entities"
    }

@router.put("/book/{book_id}/", response_model=None, tags=["Book"])
async def update_book(book_id: int, book_data: BookCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Book:
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    setattr(db_book, 'author', book_data.author)
    setattr(db_book, 'ISBN', book_data.ISBN)
    setattr(db_book, 'publicationYear', book_data.publicationYear)
    setattr(db_book, 'title', book_data.title)
    setattr(db_book, 'genre', book_data.genre.value)
    # The copies the librarian declares are the stock of the title; the copies
    # that are out on loan and the ones held by a waiting reservation are not
    # on the shelf, so they come off it.
    outstanding = count_outstanding_loans(database, db_book.id)
    reserved = count_pending_reservations(database, db_book.id)
    away = outstanding + reserved
    if book_data.copiesAvailable < away:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Cannot stock \"{db_book.title}\" with {book_data.copiesAvailable} copies: "
                f"{outstanding} are out on loan and {reserved} are reserved."
            ),
        )
    setattr(db_book, 'copiesAvailable', book_data.copiesAvailable - away)
    if book_data.loans is not None:
        requested_loans = set(book_data.loans)
        current_loans = {
            getattr(item, 'id')
            for item in database.query(Loan).filter(Loan.book_id == db_book.id).all()
        }
        loans_to_detach = current_loans - requested_loans
        if loans_to_detach:
            raise HTTPException(status_code=409, detail="Loan " + ", ".join(str(item) for item in sorted(loans_to_detach)) + " requires a book: reassign it instead of removing it")
        loans_to_attach = requested_loans - current_loans
        for related_loan_id in loans_to_attach:
            related_loan = database.query(Loan).filter(Loan.id == related_loan_id).first()
            if not related_loan:
                raise HTTPException(status_code=400, detail="Loan with id " + str(related_loan_id) + " not found")
        if loans_to_attach:
            # The loans move to this title, so their copies move with them.
            for related_loan_id in loans_to_attach:
                attached_loan = database.query(Loan).filter(Loan.id == related_loan_id).first()
                move_loan_to_book(database, attached_loan, db_book)
            database.flush()
    if book_data.managers is not None:
        existing_related_librarian_ids = [assoc._mapping["managers"] for assoc in database.execute(
            managedbooks.select().where(managedbooks.c["managedBooks"] == db_book.id))]

        related_librarians_to_remove = set(existing_related_librarian_ids) - set(book_data.managers)
        for related_librarian_id in related_librarians_to_remove:
            association = managedbooks.delete().where(
                (managedbooks.c["managedBooks"] == db_book.id) & (managedbooks.c["managers"] == related_librarian_id))
            database.execute(association)

        new_related_librarian_ids = set(book_data.managers) - set(existing_related_librarian_ids)
        for related_librarian_id in new_related_librarian_ids:
            related_librarian = database.query(Librarian).filter(Librarian.id == related_librarian_id).first()
            if related_librarian is None:
                raise HTTPException(status_code=404, detail="Librarian with ID " + str(related_librarian_id) + " not found")
            association = managedbooks.insert().values(managers=related_librarian.id, managedBooks=db_book.id)
            database.execute(association)
    database.commit()
    database.refresh(db_book)

    related_librarian_ids = database.query(managedbooks.c["managers"]).filter(managedbooks.c["managedBooks"] == db_book.id).all()
    loans_ids = database.query(Loan.id).filter(Loan.book_id == db_book.id).all()
    response_data = {
        "book": db_book,
        "librarian_ids": [x[0] for x in related_librarian_ids],
        "loans_ids": [x[0] for x in loans_ids]    }
    return response_data


def book_delete_conflict(db_book, deleting=None, wholes=()):
    """Why this Book cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_book)
        deleting = [db_book] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    related_loans = db_book.loans
    for related in (list(related_loans) if isinstance(related_loans, list) else [item for item in [related_loans] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Loan " + str(getattr(related, 'id')) + " requires at least 1 book"
    related_reservations = db_book.reservation
    for related in (list(related_reservations) if isinstance(related_reservations, list) else [item for item in [related_reservations] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Reservation " + str(getattr(related, 'id')) + " requires at least 1 book"
    return None


@router.delete("/book/{book_id}/", response_model=None, tags=["Book"])
async def delete_book(book_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)):
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    conflict = book_delete_conflict(db_book)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Book " + str(book_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_book = {
        attr.key: getattr(db_book, attr.key)
        for attr in db_book.__mapper__.column_attrs
    }
    database.delete(db_book)
    database.commit()
    return deleted_book

@router.post("/book/{book_id}/managers/{librarian_id}/", response_model=None, tags=["Book Relationships"])
async def add_managers_to_book(book_id: int, librarian_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)):
    """Add a Librarian to this Book's managers relationship"""
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    related_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if related_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")

    # Check if relationship already exists
    existing = database.query(managedbooks).filter(
        (managedbooks.c["managedBooks"] == book_id) &
        (managedbooks.c["managers"] == librarian_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = managedbooks.insert().values(managedBooks=book_id, managers=librarian_id)
    database.execute(association)
    database.commit()

    return {"message": "Librarian added to managers successfully"}


@router.delete("/book/{book_id}/managers/{librarian_id}/", response_model=None, tags=["Book Relationships"])
async def remove_managers_from_book(book_id: int, librarian_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)):
    """Remove a Librarian from this Book's managers relationship"""
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    # Check if relationship exists
    existing = database.query(managedbooks).filter(
        (managedbooks.c["managedBooks"] == book_id) &
        (managedbooks.c["managers"] == librarian_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = managedbooks.delete().where(
        (managedbooks.c["managedBooks"] == book_id) &
        (managedbooks.c["managers"] == librarian_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Librarian removed from managers successfully"}


@router.get("/book/{book_id}/managers/", response_model=None, tags=["Book Relationships"])
async def get_managers_of_book(book_id: int, database: Session = Depends(get_db)):
    """Get all Librarian entities related to this Book through managers"""
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    related_librarian_ids = database.query(managedbooks.c["managers"]).filter(managedbooks.c["managedBooks"] == book_id).all()
    related_librarian_list = database.query(Librarian).filter(Librarian.id.in_([id[0] for id in related_librarian_ids])).all()

    return {
        "book_id": book_id,
        "managers_count": len(related_librarian_list),
        "managers": related_librarian_list
    }


@router.get("/book/{book_id}/loans/", response_model=None, tags=["Book Relationships"])
async def get_loans_of_book(book_id: int, database: Session = Depends(get_db)):
    """Get all Loan entities related to this Book through loans"""
    db_book = database.query(Book).filter(Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    loans_list = database.query(Loan).filter(Loan.book_id == book_id).all()

    return {
        "book_id": book_id,
        "loans_count": len(loans_list),
        "loans": loans_list
    }


