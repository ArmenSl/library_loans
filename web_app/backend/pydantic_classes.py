from datetime import datetime, date, time
from typing import Any, List, Optional, Union, Set
from enum import Enum
from pydantic import BaseModel, field_validator, model_validator

from abc import ABC, abstractmethod

from sql_alchemy import BOOK_GENRES

############################################
# Enumerations are defined here
############################################

class Genre(Enum):
    novel = "novel"
    science = "science"
    history = "history"
    children = "children"
    other = "other"

class ReservationStatus(Enum):
    pending = "pending"
    fulfilled = "fulfilled"
    cancelled = "cancelled"

############################################
# Classes are defined here
############################################
class ReservationCreate(BaseModel):
    reservationDate: date
    status: ReservationStatus
    book: int  # N:1 Relationship (mandatory)
    member: int  # N:1 Relationship (mandatory)


class PersonCreate(ABC, BaseModel):
    email: str
    name: str

    @field_validator('email', 'name')
    @classmethod
    def validate_Person_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class MemberCreate(PersonCreate):
    membershipDate: date
    loans: Optional[List[int]] = None  # 1:N Relationship
    reservation: Optional[List[int]] = None  # 1:N Relationship


class LoanCreate(BaseModel):
    dueDate: date
    loanDate: date
    returnDate: Optional[date] = None
    book: int  # N:1 Relationship (mandatory)
    member: int  # N:1 Relationship (mandatory)

    @field_validator('book', 'member')
    @classmethod
    def validate_Loan_relation_ids(cls, v):
        """A loan links exactly one member and one book: the id must be a real one."""
        if v is None:
            raise ValueError("must not be empty")
        if v < 1:
            raise ValueError("must be a positive id")
        return v

    @model_validator(mode="after")
    def validate_Loan_dates_ordered(self):
        """The due date cannot be before the loan date, and a return cannot
        precede the loan either."""
        if self.dueDate < self.loanDate:
            raise ValueError("dueDate must not be before loanDate")
        if self.returnDate is not None and self.returnDate < self.loanDate:
            raise ValueError("returnDate must not be before loanDate")
        return self


class LibrarianCreate(PersonCreate):
    employeeId: Optional[str] = None
    managedBooks: Optional[List[int]] = None  # N:M Relationship (optional)


class BookCreate(BaseModel):
    author: str
    copiesAvailable: int
    ISBN: str
    publicationYear: int
    title: str
    # The genre a book belongs to: one of the five of the vocabulary. A book
    # created without one is an "other".
    genre: Genre = Genre.other
    loans: Optional[List[int]] = None  # 1:N Relationship
    reservation: Optional[List[int]] = None  # 1:N Relationship
    managers: Optional[List[int]] = None  # N:M Relationship (optional)

    @field_validator('author', 'ISBN', 'title')
    @classmethod
    def validate_Book_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v

    @field_validator('genre', mode='before')
    @classmethod
    def validate_Book_genre(cls, v):
        """A book's genre must be one of the five of the vocabulary."""
        if isinstance(v, Genre):
            return v
        if v is None:
            return Genre.other
        if v not in BOOK_GENRES:
            raise ValueError(
                "must be one of " + ", ".join(BOOK_GENRES)
            )
        return Genre(v)


