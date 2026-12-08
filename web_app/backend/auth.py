"""Who is acting on the API.

A librarian manages the books, members and loans; a member only borrows. The
write routes of those three collections therefore ask who is acting before they
change anything: the request must name an existing Librarian.

The acting librarian is named by the ``X-Librarian-Id`` header (the id of the
Librarian record). Reads stay open: browsing the catalogue is not a change.
"""

from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session

from database import get_db
from sql_alchemy import Librarian

# The header that names the acting librarian.
LIBRARIAN_HEADER = "X-Librarian-Id"


def resolve_librarian(librarian_id: str | None, database: Session) -> Librarian:
    """The Librarian the request acts as, or a 403 explaining who may write."""
    if librarian_id is None or not str(librarian_id).strip():
        raise HTTPException(
            status_code=403,
            detail=(
                "Only librarians may manage books, members and loans. "
                f"Send the {LIBRARIAN_HEADER} header with the id of the acting librarian."
            ),
        )
    try:
        parsed_id = int(str(librarian_id).strip())
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=403,
            detail=f"{LIBRARIAN_HEADER} must be the id of a librarian.",
        )
    librarian = database.query(Librarian).filter(Librarian.id == parsed_id).first()
    if librarian is None:
        raise HTTPException(
            status_code=403,
            detail=f"{LIBRARIAN_HEADER} {parsed_id} does not name a librarian.",
        )
    return librarian


def require_librarian(
    x_librarian_id: str | None = Header(default=None, alias=LIBRARIAN_HEADER),
    database: Session = Depends(get_db),
) -> Librarian:
    """Dependency: the acting librarian, or a 403 when the caller is not one."""
    return resolve_librarian(x_librarian_id, database)
