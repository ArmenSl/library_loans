import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from pydantic_classes import *
from sql_alchemy import *
from database import get_db, integrity_error_detail
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/librarian/", response_model=None, tags=["Librarian"])
def get_all_librarian(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Librarian)
        librarian_list = query.all()

        # Serialize with relationships included
        result = []
        for db_librarian in librarian_list:
            item_dict = db_librarian.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_book_list = database.query(Book).join(managedbooks, Book.id == managedbooks.c["managedBooks"]).filter(managedbooks.c["managers"] == db_librarian.id).all()
            item_dict['managedBooks'] = []
            for related_book_obj in related_book_list:
                related_book_dict = related_book_obj.__dict__.copy()
                related_book_dict.pop('_sa_instance_state', None)
                item_dict['managedBooks'].append(related_book_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Librarian).all()


@router.get("/librarian/count/", response_model=None, tags=["Librarian"])
def get_count_librarian(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Librarian entities"""
    count = database.query(Librarian).count()
    return {"count": count}


@router.get("/librarian/paginated/", response_model=None, tags=["Librarian"])
def get_paginated_librarian(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Librarian entities"""
    total = database.query(Librarian).count()
    librarian_list = database.query(Librarian).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": librarian_list
        }

    result = []
    for db_librarian in librarian_list:
        related_book_ids = database.query(managedbooks.c["managedBooks"]).filter(managedbooks.c["managers"] == db_librarian.id).all()
        item_data = {
            "librarian": db_librarian,
            "book_ids": [x[0] for x in related_book_ids],
        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/librarian/search/", response_model=None, tags=["Librarian"])
def search_librarian(
    email: str = None,
    name: str = None,
    employeeId: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Librarian entities by attributes"""
    query = database.query(Librarian)

    if email is not None:
        query = query.filter(Librarian.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Librarian.name.ilike(f"%{name}%"))
    if employeeId is not None:
        query = query.filter(Librarian.employeeId.ilike(f"%{employeeId}%"))

    results = query.all()
    return results


@router.get("/librarian/{librarian_id}/", response_model=None, tags=["Librarian"])
async def get_librarian(librarian_id: int, database: Session = Depends(get_db)) -> Librarian:
    db_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if db_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")

    related_book_ids = database.query(managedbooks.c["managedBooks"]).filter(managedbooks.c["managers"] == db_librarian.id).all()
    response_data = {
        "librarian": db_librarian,
        "book_ids": [x[0] for x in related_book_ids],
}
    return response_data



@router.post("/librarian/", response_model=None, tags=["Librarian"])
async def create_librarian(librarian_data: LibrarianCreate, database: Session = Depends(get_db)) -> Librarian:

    if librarian_data.managedBooks:
        for id in librarian_data.managedBooks:
            # Entity already validated before creation
            related_book = database.query(Book).filter(Book.id == id).first()
            if not related_book:
                raise HTTPException(status_code=404, detail=f"Book with ID {id} not found")

    db_librarian = Librarian(
        email=librarian_data.email,        name=librarian_data.name,        employeeId=librarian_data.employeeId        )

    database.add(db_librarian)
    database.flush()
    database.refresh(db_librarian)



    if librarian_data.managedBooks:
        for id in librarian_data.managedBooks:
            # Entity already validated before creation
            related_book = database.query(Book).filter(Book.id == id).first()
            # Create the association
            association = managedbooks.insert().values(managers=db_librarian.id, managedBooks=related_book.id)
            database.execute(association)
            database.flush()


    related_book_ids = database.query(managedbooks.c["managedBooks"]).filter(managedbooks.c["managers"] == db_librarian.id).all()
    response_data = {
        "librarian": db_librarian,
        "book_ids": [x[0] for x in related_book_ids],
    }
    database.commit()
    database.refresh(db_librarian)
    return response_data


@router.post("/librarian/bulk/", response_model=None, tags=["Librarian"])
async def bulk_create_librarian(items: list[LibrarianCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Librarian entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['managedBooks']):
        raise HTTPException(status_code=422, detail="Bulk creation of Librarian with relationships is not supported; use POST /librarian/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_librarian = Librarian(
                email=item_data.email,                name=item_data.name,                employeeId=item_data.employeeId            )
            database.add(db_librarian)
            database.flush()  # Get ID without committing
            created_items.append(db_librarian.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Librarian failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Librarian entities"
    }


@router.delete("/librarian/bulk/", response_model=None, tags=["Librarian"])
async def bulk_delete_librarian(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Librarian entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_librarian = database.query(Librarian).filter(Librarian.id == item_id).first()
        if db_librarian:
            conflict = librarian_delete_conflict(db_librarian)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Librarian " + str(item_id) + ": " + conflict)
            database.delete(db_librarian)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Librarian entities"
    }

@router.put("/librarian/{librarian_id}/", response_model=None, tags=["Librarian"])
async def update_librarian(librarian_id: int, librarian_data: LibrarianCreate, database: Session = Depends(get_db)) -> Librarian:
    db_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if db_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")

    setattr(db_librarian, 'email', librarian_data.email)
    setattr(db_librarian, 'name', librarian_data.name)
    setattr(db_librarian, 'employeeId', librarian_data.employeeId)
    if librarian_data.managedBooks is not None:
        existing_related_book_ids = [assoc._mapping["managedBooks"] for assoc in database.execute(
            managedbooks.select().where(managedbooks.c["managers"] == db_librarian.id))]

        related_books_to_remove = set(existing_related_book_ids) - set(librarian_data.managedBooks)
        for related_book_id in related_books_to_remove:
            association = managedbooks.delete().where(
                (managedbooks.c["managers"] == db_librarian.id) & (managedbooks.c["managedBooks"] == related_book_id))
            database.execute(association)

        new_related_book_ids = set(librarian_data.managedBooks) - set(existing_related_book_ids)
        for related_book_id in new_related_book_ids:
            related_book = database.query(Book).filter(Book.id == related_book_id).first()
            if related_book is None:
                raise HTTPException(status_code=404, detail="Book with ID " + str(related_book_id) + " not found")
            association = managedbooks.insert().values(managedBooks=related_book.id, managers=db_librarian.id)
            database.execute(association)
    database.commit()
    database.refresh(db_librarian)

    related_book_ids = database.query(managedbooks.c["managedBooks"]).filter(managedbooks.c["managers"] == db_librarian.id).all()
    response_data = {
        "librarian": db_librarian,
        "book_ids": [x[0] for x in related_book_ids],
    }
    return response_data


def librarian_delete_conflict(db_librarian, deleting=None, wholes=()):
    """Why this Librarian cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_librarian)
        deleting = [db_librarian] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/librarian/{librarian_id}/", response_model=None, tags=["Librarian"])
async def delete_librarian(librarian_id: int, database: Session = Depends(get_db)):
    db_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if db_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")
    conflict = librarian_delete_conflict(db_librarian)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Librarian " + str(librarian_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_librarian = {
        attr.key: getattr(db_librarian, attr.key)
        for attr in db_librarian.__mapper__.column_attrs
    }
    database.delete(db_librarian)
    database.commit()
    return deleted_librarian

@router.post("/librarian/{librarian_id}/managedBooks/{book_id}/", response_model=None, tags=["Librarian Relationships"])
async def add_managedBooks_to_librarian(librarian_id: int, book_id: int, database: Session = Depends(get_db)):
    """Add a Book to this Librarian's managedBooks relationship"""
    db_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if db_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")

    related_book = database.query(Book).filter(Book.id == book_id).first()
    if related_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    # Check if relationship already exists
    existing = database.query(managedbooks).filter(
        (managedbooks.c["managers"] == librarian_id) &
        (managedbooks.c["managedBooks"] == book_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Create the association
    association = managedbooks.insert().values(managers=librarian_id, managedBooks=book_id)
    database.execute(association)
    database.commit()

    return {"message": "Book added to managedBooks successfully"}


@router.delete("/librarian/{librarian_id}/managedBooks/{book_id}/", response_model=None, tags=["Librarian Relationships"])
async def remove_managedBooks_from_librarian(librarian_id: int, book_id: int, database: Session = Depends(get_db)):
    """Remove a Book from this Librarian's managedBooks relationship"""
    db_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if db_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")

    # Check if relationship exists
    existing = database.query(managedbooks).filter(
        (managedbooks.c["managers"] == librarian_id) &
        (managedbooks.c["managedBooks"] == book_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association
    association = managedbooks.delete().where(
        (managedbooks.c["managers"] == librarian_id) &
        (managedbooks.c["managedBooks"] == book_id)
    )
    database.execute(association)
    database.commit()

    return {"message": "Book removed from managedBooks successfully"}


@router.get("/librarian/{librarian_id}/managedBooks/", response_model=None, tags=["Librarian Relationships"])
async def get_managedBooks_of_librarian(librarian_id: int, database: Session = Depends(get_db)):
    """Get all Book entities related to this Librarian through managedBooks"""
    db_librarian = database.query(Librarian).filter(Librarian.id == librarian_id).first()
    if db_librarian is None:
        raise HTTPException(status_code=404, detail="Librarian not found")

    related_book_ids = database.query(managedbooks.c["managedBooks"]).filter(managedbooks.c["managers"] == librarian_id).all()
    related_book_list = database.query(Book).filter(Book.id.in_([id[0] for id in related_book_ids])).all()

    return {
        "librarian_id": librarian_id,
        "managedBooks_count": len(related_book_list),
        "managedBooks": related_book_list
    }



