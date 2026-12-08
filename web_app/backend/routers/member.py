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
from member_loan_quota import (
    MAX_OUTSTANDING_LOANS,
    count_member_outstanding_loans,
    remaining_loan_quota,
)
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/member/", response_model=None, tags=["Member"])
def get_all_member(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Member)
        member_list = query.all()

        # Serialize with relationships included
        result = []
        for db_member in member_list:
            item_dict = db_member.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_loan_list = database.query(Loan).filter(Loan.member_id == db_member.id).all()
            item_dict['loans'] = []
            for related_loan_obj in related_loan_list:
                related_loan_dict = related_loan_obj.__dict__.copy()
                related_loan_dict.pop('_sa_instance_state', None)
                item_dict['loans'].append(related_loan_dict)
            related_reservation_list = database.query(Reservation).filter(Reservation.member_id == db_member.id).all()
            item_dict['reservation'] = []
            for related_reservation_obj in related_reservation_list:
                related_reservation_dict = related_reservation_obj.__dict__.copy()
                related_reservation_dict.pop('_sa_instance_state', None)
                item_dict['reservation'].append(related_reservation_dict)

            # How much of the loan limit this member has used, so a reader of
            # the member table sees it without a second request.
            item_dict['outstandingLoans'] = count_member_outstanding_loans(database, db_member.id)
            item_dict['maxOutstandingLoans'] = MAX_OUTSTANDING_LOANS
            item_dict['remainingLoanQuota'] = remaining_loan_quota(database, db_member.id)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        members = database.query(Member).all()
        # The loan figures travel with every member: they are read-only facts
        # about the member, never something a client sends.
        result = []
        for db_member in members:
            item_dict = db_member.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)
            item_dict['outstandingLoans'] = count_member_outstanding_loans(database, db_member.id)
            item_dict['maxOutstandingLoans'] = MAX_OUTSTANDING_LOANS
            item_dict['remainingLoanQuota'] = remaining_loan_quota(database, db_member.id)
            result.append(item_dict)
        return result


@router.get("/member/count/", response_model=None, tags=["Member"])
def get_count_member(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Member entities"""
    count = database.query(Member).count()
    return {"count": count}


@router.get("/member/paginated/", response_model=None, tags=["Member"])
def get_paginated_member(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Member entities"""
    total = database.query(Member).count()
    member_list = database.query(Member).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": member_list
        }

    result = []
    for db_member in member_list:
        loans_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
        reservation_ids = database.query(Reservation.id).filter(Reservation.member_id == db_member.id).all()
        item_data = {
            "member": db_member,
            "loans_ids": [x[0] for x in loans_ids],            "reservation_ids": [x[0] for x in reservation_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/member/search/", response_model=None, tags=["Member"])
def search_member(
    email: str = None,
    name: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Member entities by attributes"""
    query = database.query(Member)

    if email is not None:
        query = query.filter(Member.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Member.name.ilike(f"%{name}%"))

    results = query.all()
    return results


@router.get("/member/{member_id}/", response_model=None, tags=["Member"])
async def get_member(member_id: int, database: Session = Depends(get_db)) -> Member:
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    loans_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
    reservation_ids = database.query(Reservation.id).filter(Reservation.member_id == db_member.id).all()
    # The loan figures travel with the member: how much of the loan limit is
    # used, and how many loans the member may still take.
    member_dict = db_member.__dict__.copy()
    member_dict.pop('_sa_instance_state', None)
    member_dict['outstandingLoans'] = count_member_outstanding_loans(database, db_member.id)
    member_dict['maxOutstandingLoans'] = MAX_OUTSTANDING_LOANS
    member_dict['remainingLoanQuota'] = remaining_loan_quota(database, db_member.id)
    response_data = {
        "member": member_dict,
        "loans_ids": [x[0] for x in loans_ids],        "reservation_ids": [x[0] for x in reservation_ids]}
    return response_data



@router.post("/member/", response_model=None, tags=["Member"])
async def create_member(member_data: MemberCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Member:


    db_member = Member(
        email=member_data.email,        name=member_data.name,        membershipDate=member_data.membershipDate        )

    database.add(db_member)
    database.flush()
    database.refresh(db_member)

    if member_data.loans:
        # Validate that all Loan IDs exist
        for related_loan_id in member_data.loans:
            related_loan = database.query(Loan).filter(Loan.id == related_loan_id).first()
            if not related_loan:
                raise HTTPException(status_code=400, detail=f"Loan with id {related_loan_id} not found")

        # Update the related entities with the new foreign key
        database.query(Loan).filter(Loan.id.in_(member_data.loans)).update(
            {Loan.member_id: db_member.id}, synchronize_session=False
        )
        database.flush()
    if member_data.reservation:
        # Validate that all Reservation IDs exist
        for related_reservation_id in member_data.reservation:
            related_reservation = database.query(Reservation).filter(Reservation.id == related_reservation_id).first()
            if not related_reservation:
                raise HTTPException(status_code=400, detail=f"Reservation with id {related_reservation_id} not found")

        # Update the related entities with the new foreign key
        database.query(Reservation).filter(Reservation.id.in_(member_data.reservation)).update(
            {Reservation.member_id: db_member.id}, synchronize_session=False
        )
        database.flush()




    loans_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
    reservation_ids = database.query(Reservation.id).filter(Reservation.member_id == db_member.id).all()
    response_data = {
        "member": db_member,
        "loans_ids": [x[0] for x in loans_ids],        "reservation_ids": [x[0] for x in reservation_ids]    }
    database.commit()
    database.refresh(db_member)
    return response_data


@router.post("/member/bulk/", response_model=None, tags=["Member"])
async def bulk_create_member(items: list[MemberCreate], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Create multiple Member entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['loans', 'reservation']):
        raise HTTPException(status_code=422, detail="Bulk creation of Member with relationships is not supported; use POST /member/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_member = Member(
                email=item_data.email,                name=item_data.name,                membershipDate=item_data.membershipDate            )
            database.add(db_member)
            database.flush()  # Get ID without committing
            created_items.append(db_member.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Member failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Member entities"
    }


@router.delete("/member/bulk/", response_model=None, tags=["Member"])
async def bulk_delete_member(ids: list[int], database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> dict:
    """Delete multiple Member entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Member can violate required relationships and is not supported; use the individual DELETE /member/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_member = database.query(Member).filter(Member.id == item_id).first()
        if db_member:
            conflict = member_delete_conflict(db_member)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Member " + str(item_id) + ": " + conflict)
            database.delete(db_member)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Member entities"
    }

@router.put("/member/{member_id}/", response_model=None, tags=["Member"])
async def update_member(member_id: int, member_data: MemberCreate, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)) -> Member:
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    setattr(db_member, 'email', member_data.email)
    setattr(db_member, 'name', member_data.name)
    setattr(db_member, 'membershipDate', member_data.membershipDate)
    if member_data.loans is not None:
        requested_loans = set(member_data.loans)
        current_loans = {
            getattr(item, 'id')
            for item in database.query(Loan).filter(Loan.member_id == db_member.id).all()
        }
        loans_to_detach = current_loans - requested_loans
        if loans_to_detach:
            raise HTTPException(status_code=409, detail="Loan " + ", ".join(str(item) for item in sorted(loans_to_detach)) + " requires a member: reassign it instead of removing it")
        loans_to_attach = requested_loans - current_loans
        for related_loan_id in loans_to_attach:
            related_loan = database.query(Loan).filter(Loan.id == related_loan_id).first()
            if not related_loan:
                raise HTTPException(status_code=400, detail="Loan with id " + str(related_loan_id) + " not found")
        if loans_to_attach:
            database.query(Loan).filter(Loan.id.in_(loans_to_attach)).update(
                {Loan.member_id: db_member.id}, synchronize_session=False
            )
    if member_data.reservation is not None:
        requested_reservation = set(member_data.reservation)
        current_reservation = {
            getattr(item, 'id')
            for item in database.query(Reservation).filter(Reservation.member_id == db_member.id).all()
        }
        reservation_to_detach = current_reservation - requested_reservation
        if reservation_to_detach:
            raise HTTPException(status_code=409, detail="Reservation " + ", ".join(str(item) for item in sorted(reservation_to_detach)) + " requires a member: reassign it instead of removing it")
        reservation_to_attach = requested_reservation - current_reservation
        for related_reservation_id in reservation_to_attach:
            related_reservation = database.query(Reservation).filter(Reservation.id == related_reservation_id).first()
            if not related_reservation:
                raise HTTPException(status_code=400, detail="Reservation with id " + str(related_reservation_id) + " not found")
        if reservation_to_attach:
            database.query(Reservation).filter(Reservation.id.in_(reservation_to_attach)).update(
                {Reservation.member_id: db_member.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_member)

    loans_ids = database.query(Loan.id).filter(Loan.member_id == db_member.id).all()
    reservation_ids = database.query(Reservation.id).filter(Reservation.member_id == db_member.id).all()
    response_data = {
        "member": db_member,
        "loans_ids": [x[0] for x in loans_ids],        "reservation_ids": [x[0] for x in reservation_ids]    }
    return response_data


def member_delete_conflict(db_member, deleting=None, wholes=()):
    """Why this Member cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_member)
        deleting = [db_member] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    related_loans = db_member.loans
    for related in (list(related_loans) if isinstance(related_loans, list) else [item for item in [related_loans] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Loan " + str(getattr(related, 'id')) + " requires at least 1 member"
    related_reservation = db_member.reservation
    for related in (list(related_reservation) if isinstance(related_reservation, list) else [item for item in [related_reservation] if item is not None]):
        remaining = 0
        if related not in deleting and remaining < 1:
            return "Reservation " + str(getattr(related, 'id')) + " requires at least 1 member"
    return None


@router.delete("/member/{member_id}/", response_model=None, tags=["Member"])
async def delete_member(member_id: int, database: Session = Depends(get_db), acting: Librarian = Depends(require_librarian)):
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    conflict = member_delete_conflict(db_member)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Member " + str(member_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_member = {
        attr.key: getattr(db_member, attr.key)
        for attr in db_member.__mapper__.column_attrs
    }
    database.delete(db_member)
    database.commit()
    return deleted_member


@router.get("/member/{member_id}/loans/", response_model=None, tags=["Member Relationships"])
async def get_loans_of_member(member_id: int, database: Session = Depends(get_db)):
    """Get all Loan entities related to this Member through loans"""
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    loans_list = database.query(Loan).filter(Loan.member_id == member_id).all()

    return {
        "member_id": member_id,
        "loans_count": len(loans_list),
        "loans": loans_list
    }

@router.get("/member/{member_id}/reservation/", response_model=None, tags=["Member Relationships"])
async def get_reservation_of_member(member_id: int, database: Session = Depends(get_db)):
    """Get all Reservation entities related to this Member through reservation"""
    db_member = database.query(Member).filter(Member.id == member_id).first()
    if db_member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    reservation_list = database.query(Reservation).filter(Reservation.member_id == member_id).all()

    return {
        "member_id": member_id,
        "reservation_count": len(reservation_list),
        "reservation": reservation_list
    }


