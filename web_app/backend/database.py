import os
import logging
import re
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from sqlalchemy import create_engine, inspect as sa_inspect, text as sa_text
from sqlalchemy.orm import sessionmaker
from sql_alchemy import Base, _configure_sqlite_engine, BOOK_GENRES, BOOK_GENRE_DEFAULT

logger = logging.getLogger(__name__)

############################################
#
#   Initialize the database
#
############################################

def migrate_book_genre(engine):
    """Give every book a genre.

    The genre arrived after the books did: a database created before the
    change has a `book` table without the column, and its rows have no genre
    to show. Adding the column with the default fills those rows with
    "other" instead of leaving them empty (or refusing them at the check
    constraint).
    """
    inspector = sa_inspect(engine)
    if "book" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("book")}
    # The genres and the default come from the model's own vocabulary, never
    # from a request, so they can be written into the statement as they are.
    allowed = ", ".join("'%s'" % genre for genre in BOOK_GENRES)
    with engine.begin() as connection:
        if "genre" not in columns:
            logger.info("Adding the genre column to the existing book table.")
            # SQLite does not accept a bound parameter as the default of an
            # added column, so the default is written into the statement.
            connection.execute(sa_text(
                "ALTER TABLE book ADD COLUMN genre VARCHAR(4000) NOT NULL DEFAULT '%s'"
                % BOOK_GENRE_DEFAULT
            ))
            # The table that predates the genre carries no check constraint
            # either. Rebuild it around one, so the database enforces the
            # vocabulary here as it does on a fresh database.
            _add_book_genre_constraint(connection)
        # Rows written before the column existed (or with an empty genre) get
        # the default, so no book is left without one.
        connection.execute(sa_text(
            "UPDATE book SET genre = '%s' WHERE genre IS NULL OR genre = ''" % BOOK_GENRE_DEFAULT
        ))
        # Rows that carry a genre outside the vocabulary would fail the check
        # constraint on the next write; fold them back into "other".
        connection.execute(sa_text(
            "UPDATE book SET genre = '%s' WHERE genre NOT IN (%s)" % (BOOK_GENRE_DEFAULT, allowed)
        ))
    logger.info("Every book carries a genre.")


def _add_book_genre_constraint(connection):
    """Rebuild the book table with the genre check constraint.

    SQLite cannot add a constraint to an existing table, so the table is
    copied into a new one that carries the constraint, the rows are moved
    over and the old table is replaced.
    """
    logger.info("Adding the genre check constraint to the existing book table.")
    connection.execute(sa_text(
        "CREATE TABLE book_with_genre_check ("
        " id INTEGER PRIMARY KEY, "
        " title VARCHAR(4000) NOT NULL, "
        " author VARCHAR(4000) NOT NULL, "
        " \"ISBN\" VARCHAR(4000) NOT NULL, "
        " publicationYear INTEGER NOT NULL, "
        " copiesAvailable INTEGER NOT NULL, "
        " genre VARCHAR(4000) NOT NULL DEFAULT '%s', "
        " CONSTRAINT book_genre_check CHECK (genre IN (%s))"
        ")" % (BOOK_GENRE_DEFAULT, ", ".join("'%s'" % genre for genre in BOOK_GENRES))
    ))
    connection.execute(sa_text(
        "INSERT INTO book_with_genre_check "
        "(id, title, author, \"ISBN\", publicationYear, copiesAvailable, genre) "
        "SELECT id, title, author, \"ISBN\", publicationYear, copiesAvailable, "
        " COALESCE(NULLIF(genre, ''), '%s') FROM book" % BOOK_GENRE_DEFAULT
    ))
    connection.execute(sa_text("DROP TABLE book"))
    connection.execute(sa_text("ALTER TABLE book_with_genre_check RENAME TO book"))

def init_db():
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")
    # check_same_thread is a SQLite-only argument; do not pass it to other drivers
    connect_args = {"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}
    if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
        # Folder for the default local SQLite database; other DBMS need no local directory
        os.makedirs("data", exist_ok=True)
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args=connect_args,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=False
    )
    _configure_sqlite_engine(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    # A database that already had books gains the genre they were missing.
    migrate_book_genre(engine)
    seed_first_librarian(SessionLocal())
    return SessionLocal


def seed_first_librarian(session):
    """Make sure somebody can act: books, members and loans are managed by
    librarians, so a fresh database would otherwise refuse every write.

    The seed only runs when there is no librarian at all; it never overwrites
    or duplicates an existing one.
    """
    from sql_alchemy import Librarian

    try:
        if session.query(Librarian).count() > 0:
            return
        session.add(Librarian(name="Library Manager", email="manager@library.org", employeeId="E-000"))
        session.commit()
        logger.info("Seeded the first librarian so the collections can be managed.")
    except Exception as exc:
        session.rollback()
        logger.warning("Could not seed the first librarian: %s", exc)

# Initialize database session
SessionLocal = init_db()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as exc:
        db.rollback()
        # A 4xx answer is the client's mistake, not a failure of the server.
        client_error = isinstance(exc, RequestValidationError) or (
            isinstance(exc, HTTPException) and exc.status_code < 500)
        if not client_error:
            logger.error("Database session rollback due to exception")
        raise
    finally:
        db.close()


def integrity_error_detail(exc) -> str:
    """What a constraint violation tells the client.

    A duplicate value or a broken reference gets a sentence, naming the class
    and field when the driver names them. Any other violation keeps the first
    line of the driver's text, which classifies it ("NOT NULL constraint
    failed: book.title"). PostgreSQL's DETAIL line and those after it can
    carry the values of the rejected row, in any language.
    """
    driver_text = str(getattr(exc, "orig", exc))
    lowered = driver_text.lower()
    if any(phrase in lowered for phrase in ("unique constraint", "duplicate key", "duplicate entry")):
        class_names = {mapper.local_table.name: mapper.class_.__name__ for mapper in Base.registry.mappers}
        fields = [
            (class_names.get(table.name, table.name), column.name)
            for table in Base.metadata.tables.values()
            for column in table.columns
            if re.search(rf"(?<![\w.]){re.escape(table.name)}\.{re.escape(column.name)}(?!\w)", driver_text)
            or f'"{table.name}_{column.name}_key"' in driver_text
        ]
        if len(fields) == 1:
            return f"{fields[0][0]} with this {fields[0][1]} already exists"
        return "A record with the same values already exists"
    if "foreign key constraint" in lowered:
        return "The record refers to a record that does not exist, or another record still refers to it"
    return re.split(r"\n|\s*DETAIL:", driver_text, maxsplit=1)[0]