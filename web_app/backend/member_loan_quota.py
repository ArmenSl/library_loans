"""How many loans a member may have out at the same time.

A member may have at most ``MAX_OUTSTANDING_LOANS`` loans that have not been
returned yet (a loan without a return date). The limit is a property of the
member's loans, so it cannot live in a CHECK constraint on a single table: it is
enforced here, in the one place every path that changes a loan goes through.

The helpers live in their own module because several routes need them: the
loan routes create and edit loans, and the member routes report the count so a
reader can see how much of the quota a member has left.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from sql_alchemy import Loan, Member

# The number of loans a member may have out at the same time.
MAX_OUTSTANDING_LOANS = 3


def count_member_outstanding_loans(
    database: Session, member_id: int, exclude_loan_id: int | None = None
) -> int:
    """How many loans of this member are still out (loans without a return date).

    ``exclude_loan_id`` leaves one loan out of the count: the loan being edited
    is already counted, and it must not count itself twice.
    """
    query = database.query(Loan).filter(
        Loan.member_id == member_id,
        Loan.returnDate.is_(None),
    )
    if exclude_loan_id is not None:
        query = query.filter(Loan.id != exclude_loan_id)
    return query.count()


def remaining_loan_quota(database: Session, member_id: int, exclude_loan_id: int | None = None) -> int:
    """How many more loans this member may have out at the same time."""
    outstanding = count_member_outstanding_loans(database, member_id, exclude_loan_id)
    return max(0, MAX_OUTSTANDING_LOANS - outstanding)


def check_member_loan_quota(
    database: Session,
    member: Member,
    exclude_loan_id: int | None = None,
    adding_outstanding: bool = True,
) -> None:
    """Refuse a loan that would put the member over their limit.

    A loan that is already returned holds no copy out, so it never counts
    against the limit. ``adding_outstanding`` says whether the loan being
    written counts as one more loan out.
    """
    if not adding_outstanding:
        return
    outstanding = count_member_outstanding_loans(database, member.id, exclude_loan_id)
    if outstanding >= MAX_OUTSTANDING_LOANS:
        raise HTTPException(
            status_code=409,
            detail=(
                f'"{member.name}" already has {outstanding} loans that have not been '
                f"returned. A member may have at most {MAX_OUTSTANDING_LOANS}."
            ),
        )
