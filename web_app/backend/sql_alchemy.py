import enum
import os
# Both spellings are bound on purpose. Generated code uses the trailing-
# underscore aliases so a modelled class named List, Optional or DateTime
# cannot shadow them. The PLAIN names are imported too because this file is
# routinely edited afterwards by an LLM, which writes ordinary Python and has
# no reason to know about the aliasing convention; without the plain names
# such edits fail to import:
#
#     Mapped_[Optional[int]]        undefined name 'Optional'
#     mapped_column(DateTime())     undefined name 'DateTime'
#
# so every aliased name below is bound both ways.
from typing import List, Optional, List as List_, Optional as Optional_
from sqlalchemy import (
    create_engine, Enum, UniqueConstraint as _UniqueConstraint, event as _sa_event,
    Boolean, CheckConstraint, Column, Date, DateTime, Float, ForeignKey, Integer,
    Interval, PickleType, String, Table, Text, Time,
    Column as Column_, ForeignKey as ForeignKey_, Table as Table_,
    Text as Text_, Boolean as Boolean_, String as String_, Date as Date_,
    Time as Time_, DateTime as DateTime_, Float as Float_, Integer as Integer_,
    Interval as Interval_, PickleType as PickleType_,
    CheckConstraint as CheckConstraint_,
)
from sqlalchemy.ext.declarative import AbstractConcreteBase
from sqlalchemy.orm import (
    column_property, DeclarativeBase, Mapped, Mapped as Mapped_, mapped_column,
    relationship
)
from datetime import datetime as dt_datetime, time as dt_time, date as dt_date, timedelta as dt_timedelta
from uuid import uuid4 as _uuid4


def _new_str_id() -> str:
    """Server-side surrogate for string primary keys named ``id``.

    A string PK has no autoincrement; without a default every INSERT dies
    on NOT NULL (the id is in nobody's hands: create schemas rightly
    exclude the server-owned ``id``, so the server must mint it).
    """
    return _uuid4().hex


def _configure_sqlite_engine(engine):
    """Enforce declared foreign keys on every SQLite connection."""
    if engine.dialect.name == "sqlite":
        @_sa_event.listens_for(engine, "connect")
        def _enable_foreign_keys(connection, _record):
            previous_autocommit = getattr(connection, "autocommit", None)
            if previous_autocommit is not None:
                connection.autocommit = True
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()
                if previous_autocommit is not None:
                    connection.autocommit = previous_autocommit


class Base(DeclarativeBase):
    pass


# Definitions of Enumerations
class Genre(enum.Enum):
    novel = "novel"
    science = "science"
    history = "history"
    children = "children"
    other = "other"


class ReservationStatus(enum.Enum):
    pending = "pending"
    fulfilled = "fulfilled"
    cancelled = "cancelled"


# The genres a book may carry. The vocabulary is fixed: a book is either a
# novel, science, history, children's title, or none of those ("other").
BOOK_GENRES = ("novel", "science", "history", "children", "other")
# The genre a book gets when none is declared.
BOOK_GENRE_DEFAULT = "other"

# The states a reservation may be in. The vocabulary is fixed: a reservation
# waits for its title ("pending"), has been handed over ("fulfilled"), or was
# given up ("cancelled").
RESERVATION_STATUSES = ("pending", "fulfilled", "cancelled")
# The state a reservation gets when none is declared.
RESERVATION_STATUS_DEFAULT = "pending"



# Tables definition for many-to-many relationships
managedbooks = Table_(
    "managedbooks",
    Base.metadata,
    Column_("managedBooks", ForeignKey_("book.id"), primary_key=True),
    Column_("managers", ForeignKey_("librarian.id"), primary_key=True),
)

# Tables definition
class Person(AbstractConcreteBase, Base):
    strict_attrs = True
    id: Mapped_[int] = mapped_column(primary_key=True)
    name: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    email: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))

class Member(Person):
    __tablename__ = "member"
    id: Mapped_[int] = mapped_column(primary_key=True)
    membershipDate: Mapped_[dt_date] = mapped_column(Date_)
    __mapper_args__ = {
        "polymorphic_identity": "member",
        "concrete": True,
    }

class Loan(Base):
    __tablename__ = "loan"
    id: Mapped_[int] = mapped_column(primary_key=True)
    loanDate: Mapped_[dt_date] = mapped_column(Date_)
    dueDate: Mapped_[dt_date] = mapped_column(Date_)
    returnDate: Mapped_[Optional_[dt_date]] = mapped_column(Date_, nullable=True)
    book_id: Mapped_[int] = mapped_column(ForeignKey_("book.id"))
    member_id: Mapped_[int] = mapped_column(ForeignKey_("member.id"))

class Librarian(Person):
    __tablename__ = "librarian"
    id: Mapped_[int] = mapped_column(primary_key=True)
    employeeId: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    __mapper_args__ = {
        "polymorphic_identity": "librarian",
        "concrete": True,
    }

class Book(Base):
    __tablename__ = "book"
    id: Mapped_[int] = mapped_column(primary_key=True)
    title: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    author: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    ISBN: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    publicationYear: Mapped_[int] = mapped_column(Integer_)
    copiesAvailable: Mapped_[int] = mapped_column(Integer_)
    genre: Mapped_[str] = mapped_column(
        Text_().with_variant(String_(4000), "oracle"),
        nullable=False,
        default=BOOK_GENRE_DEFAULT,
        server_default=BOOK_GENRE_DEFAULT,
    )
    __table_args__ = (
        # Only the five genres of the vocabulary are stored; the database
        # refuses anything else, whatever the application allows through.
        CheckConstraint_(
            "genre IN ('novel', 'science', 'history', 'children', 'other')",
            name="book_genre_check",
        ),
    )

class Reservation(Base):
    __tablename__ = "reservation"
    id: Mapped_[int] = mapped_column(primary_key=True)
    reservationDate: Mapped_[dt_date] = mapped_column(Date_)
    status: Mapped_[str] = mapped_column(
        Text_().with_variant(String_(4000), "oracle"),
        nullable=False,
        default=RESERVATION_STATUS_DEFAULT,
        server_default=RESERVATION_STATUS_DEFAULT,
    )
    book_id: Mapped_[int] = mapped_column(ForeignKey_("book.id"))
    member_id: Mapped_[int] = mapped_column(ForeignKey_("member.id"))
    __table_args__ = (
        # Only the three states of the vocabulary are stored; the database
        # refuses anything else, whatever the application allows through.
        CheckConstraint_(
            "status IN ('pending', 'fulfilled', 'cancelled')",
            name="reservation_status_check",
        ),
    )


#--- Relationships of the member table
Member.loans: Mapped_[List_["Loan"]] = relationship("Loan", back_populates="member", foreign_keys=[Loan.member_id])

#--- Relationships of the loan table

Loan.book: Mapped_["Book"] = relationship("Book", back_populates="loans", uselist=False, foreign_keys=[Loan.book_id])

Loan.member: Mapped_["Member"] = relationship("Member", back_populates="loans", uselist=False, foreign_keys=[Loan.member_id])

#--- Relationships of the librarian table
Librarian.managedBooks: Mapped_[List_["Book"]] = relationship("Book", secondary=managedbooks, back_populates="managers")

#--- Relationships of the book table
Book.loans: Mapped_[List_["Loan"]] = relationship("Loan", back_populates="book", foreign_keys=[Loan.book_id])
Book.managers: Mapped_[List_["Librarian"]] = relationship("Librarian", secondary=managedbooks, back_populates="managedBooks")
Book.reservation: Mapped_[List_["Reservation"]] = relationship("Reservation", back_populates="book", foreign_keys=[Reservation.book_id])

#--- Relationships of the member table
Member.reservation: Mapped_[List_["Reservation"]] = relationship("Reservation", back_populates="member", foreign_keys=[Reservation.member_id])

#--- Relationships of the reservation table
Reservation.book: Mapped_["Book"] = relationship("Book", back_populates="reservation", uselist=False, foreign_keys=[Reservation.book_id])
Reservation.member: Mapped_["Member"] = relationship("Member", back_populates="reservation", uselist=False, foreign_keys=[Reservation.member_id])

# Database connection (override the default with the DATABASE_URL environment variable)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")  # SQLite connection
engine = create_engine(DATABASE_URL)
_configure_sqlite_engine(engine)

if __name__ == "__main__":
    # Create tables in the database only when this module is executed directly,
    # so importing it never touches the database as a side effect.
    if DATABASE_URL.startswith("sqlite"):
        os.makedirs("data", exist_ok=True)  # folder for the default SQLite database
    Base.metadata.create_all(engine, checkfirst=True)