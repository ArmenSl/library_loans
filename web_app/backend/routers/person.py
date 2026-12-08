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


@router.get("/person/", response_model=None, tags=["Person"])
def get_all_person(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    return database.query(Person).all()


@router.get("/person/count/", response_model=None, tags=["Person"])
def get_count_person(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Person entities"""
    count = database.query(Person).count()
    return {"count": count}


@router.get("/person/paginated/", response_model=None, tags=["Person"])
def get_paginated_person(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Person entities"""
    total = database.query(Person).count()
    person_list = database.query(Person).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": person_list
    }
@router.get("/person/search/", response_model=None, tags=["Person"])
def search_person(
    email: str = None,
    name: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Person entities by attributes"""
    query = database.query(Person)

    if email is not None:
        query = query.filter(Person.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Person.name.ilike(f"%{name}%"))

    results = query.all()
    return results


@router.get("/person/{person_id}/", response_model=None, tags=["Person"])
async def get_person(person_id: int, database: Session = Depends(get_db)) -> Person:
    db_person = database.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")

    response_data = {
        "person": db_person,
}
    return response_data






@router.delete("/person/bulk/", response_model=None, tags=["Person"])
async def bulk_delete_person(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Person entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_person = database.query(Person).filter(Person.id == item_id).first()
        if db_person:
            conflict = person_delete_conflict(db_person)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Person " + str(item_id) + ": " + conflict)
            database.delete(db_person)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Person entities"
    }

@router.put("/person/{person_id}/", response_model=None, tags=["Person"])
async def update_person(person_id: int, person_data: PersonCreate, database: Session = Depends(get_db)) -> Person:
    db_person = database.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")

    setattr(db_person, 'email', person_data.email)
    setattr(db_person, 'name', person_data.name)
    database.commit()
    database.refresh(db_person)

    return db_person


def person_delete_conflict(db_person, deleting=None, wholes=()):
    """Why this Person cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_person)
        deleting = [db_person] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/person/{person_id}/", response_model=None, tags=["Person"])
async def delete_person(person_id: int, database: Session = Depends(get_db)):
    db_person = database.query(Person).filter(Person.id == person_id).first()
    if db_person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    conflict = person_delete_conflict(db_person)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Person " + str(person_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_person = {
        attr.key: getattr(db_person, attr.key)
        for attr in db_person.__mapper__.column_attrs
    }
    database.delete(db_person)
    database.commit()
    return deleted_person



