// The records and request bodies of the backend API, generated from the domain model
// "Class_Diagram" with the backend (its api_contract.json and API.md say the same).
// Regenerating rewrites this file: put your own types elsewhere.
//
// A relation is written and read under different keys: a create/update body WRITES the
// association end with ids (`<Class>Create`), a record READ back carries the foreign-key
// column `<end>_id` of the side that holds it (`<Class>`). A name this file derives that is
// already a class or enumeration of the model gets a number (`TaskCreate2`).

/** The genre a book may carry: the model's Genre enumeration. */
export type Genre = "novel" | "science" | "history" | "children" | "other";

/** The state a reservation may be in: the model's ReservationStatus enumeration. */
export type ReservationStatus = "pending" | "fulfilled" | "cancelled";

/** Book as every read returns it. */
export interface Book {
  id: number;
  ISBN: string;
  author: string;
  copiesAvailable: number;
  genre: Genre;
  publicationYear: number;
  title: string;
}

/** The body that creates or updates Book (PUT replaces every field). */
export interface BookCreate {
  ISBN: string;
  author: string;
  copiesAvailable: number;
  publicationYear: number;
  title: string;
  genre?: Genre | null;
  loans?: number[] | null;
  managers?: number[] | null;
  reservation?: number[] | null;
}

/** Book with its related records (GET /book/?detailed=true). */
export interface BookDetailed extends Book {
  managers: Librarian[];
  loans: Loan[];
}

/** Filters of GET /book/search/: text matches a substring, any other value exactly. */
export interface BookSearch {
  ISBN?: string;
  author?: string;
  copiesAvailable?: number;
  genre?: Genre;
  publicationYear?: number;
  title?: string;
}

/** Librarian as every read returns it. */
export interface Librarian {
  id: number;
  employeeId: string | null;
  email: string;
  name: string;
}

/** The body that creates or updates Librarian (PUT replaces every field). */
export interface LibrarianCreate {
  email: string;
  name: string;
  employeeId?: string | null;
  managedBooks?: number[] | null;
}

/** Librarian with its related records (GET /librarian/?detailed=true). */
export interface LibrarianDetailed extends Librarian {
  managedBooks: Book[];
}

/** Filters of GET /librarian/search/: text matches a substring, any other value exactly. */
export interface LibrarianSearch {
  email?: string;
  name?: string;
  employeeId?: string;
}

/** Loan as every read returns it. */
export interface Loan {
  id: number;
  dueDate: string;
  loanDate: string;
  returnDate: string | null;
  book_id: number;
  member_id: number;
}

/** The body that creates or updates Loan (PUT replaces every field). */
export interface LoanCreate {
  dueDate: string;
  loanDate: string;
  returnDate?: string | null;
  book: number;
  member: number;
}

/** Loan with its related records (GET /loan/?detailed=true). */
export interface LoanDetailed extends Loan {
  book: Book | null;
  member: Member | null;
}

/** Member as every read returns it. */
export interface Member {
  id: number;
  membershipDate: string;
  email: string;
  name: string;
  /** Loans this member has out (returnDate is null). Read-only. */
  outstandingLoans: number;
  /** The most loans this member may have out at once. Read-only. */
  maxOutstandingLoans: number;
  /** How many more loans this member may take. Read-only. */
  remainingLoanQuota: number;
}

/** The body that creates or updates Member (PUT replaces every field). */
export interface MemberCreate {
  email: string;
  name: string;
  membershipDate: string;
  loans?: number[] | null;
  reservation?: number[] | null;
}

/** Member with its related records (GET /member/?detailed=true). */
export interface MemberDetailed extends Member {
  loans: Loan[];
}

/** Filters of GET /member/search/: text matches a substring, any other value exactly. */
export interface MemberSearch {
  email?: string;
  name?: string;
}

/** Person as every read returns it. */
export interface Person {
  id: number;
  email: string;
  name: string;
  type: string | null;
}

/** The body that creates or updates Person (PUT replaces every field). */
export interface PersonCreate {
  email: string;
  name: string;
}

/** Filters of GET /person/search/: text matches a substring, any other value exactly. */
export interface PersonSearch {
  email?: string;
  name?: string;
}

/** Reservation as every read returns it. */
export interface Reservation {
  id: number;
  reservationDate: string;
  status: ReservationStatus;
  book_id: number;
  member_id: number;
}

/** The body that creates or updates Reservation (PUT replaces every field). */
export interface ReservationCreate {
  reservationDate: string;
  status: ReservationStatus;
  book: number;
  member: number;
}

/** Reservation with its related records (GET /reservation/?detailed=true). */
export interface ReservationDetailed extends Reservation {
  book: Book | null;
  member: Member | null;
}

/** Filters of GET /reservation/search/: text matches a substring, any other value exactly. */
export interface ReservationSearch {
  status?: ReservationStatus;
  book?: number;
  member?: number;
  reservationDate?: string;
}
