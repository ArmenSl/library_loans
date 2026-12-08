# Class_Diagram API

Generated from the domain model, like `api_contract.json` (the same facts, machine-readable) and the
frontend's typed client `src/api/generated/client.ts`. Regenerating the backend rewrites this file.

- Base URL: `VITE_API_URL` (default `http://localhost:8000`). Paths end with `/` except `/health` and `/statistics`.
- A relation is WRITTEN by its end name holding ids (`project: 3`, `tags: [1, 2]`) and READ back as a
  foreign-key column (`project_id`) on the record that holds it; lists of related records come from the
  relation routes or `?detailed=true`.
- Errors: a route's own error is `{"error": str, "message": str | object, "detail": str | object}` (show `detail`);
  request validation (422) is `{"detail": [{"loc": [..., field], "msg": str, "type": str}]}`;
  an unexpected failure is a plain-text 500 `Internal Server Error`.

## Enumerations

- `Genre`: "novel" | "science" | "history" | "children" | "other"

## Book

- Primary key `id` (int); path parameter `book_id` (int).
- Record (what reads return): `id` int, `ISBN` str, `author` str, `copiesAvailable` int, `genre` "novel" | "science" | "history" | "children" | "other", `publicationYear` int, `title` str
- `BookCreate` (POST and PUT body; PUT replaces every field): `ISBN` (str, required), `author` (str, required), `copiesAvailable` (int, required), `publicationYear` (int, required), `title` (str, required), `genre` ("novel" | "science" | "history" | "children" | "other", optional, nullable; defaults to `other`), `loans` (int[], optional, nullable), `managers` (int[], optional, nullable)
- `?detailed=true` adds: `managers` Librarian[], `loans` Loan[]

- `GET /book/`; query `detailed` bool = false -> `Book[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /book/count/` -> `{"count": int}`
- `GET /book/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Book[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /book/search/`; query `ISBN` str (substring match), `author` str (substring match), `copiesAvailable` int, `genre` "novel" | "science" | "history" | "children" | "other", `publicationYear` int, `title` str (substring match) -> `Book[]` (a JSON array)
- `GET /book/{book_id}/` -> `{"book": Book, "librarian_ids": int[], "loans_ids": int[]}` (the record is under `"book"`)
- `POST /book/`; body `BookCreate` -> `{"book": Book, "librarian_ids": int[], "loans_ids": int[]}` (the record is under `"book"`)
- `POST /book/bulk/`; body `BookCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /book/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /book/{book_id}/`; body `BookCreate` -> `{"book": Book, "librarian_ids": int[], "loans_ids": int[]}` (the record is under `"book"`)
- `DELETE /book/{book_id}/` -> `Book` record
- `POST /book/{book_id}/managers/{librarian_id}/` -> `{"message": str}`
- `DELETE /book/{book_id}/managers/{librarian_id}/` -> `{"message": str}`
- `GET /book/{book_id}/managers/` -> `{"book_id": id, "managers_count": int, "managers": Librarian[]}`
- `GET /book/{book_id}/loans/` -> `{"book_id": id, "loans_count": int, "loans": Loan[]}`

## Librarian

- Primary key `id` (int); path parameter `librarian_id` (int).
- Record (what reads return): `id` int, `employeeId` str | null, `email` str, `name` str
- `LibrarianCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `employeeId` (str, optional, nullable), `managedBooks` (int[], optional, nullable)
- `?detailed=true` adds: `managedBooks` Book[]

- `GET /librarian/`; query `detailed` bool = false -> `Librarian[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /librarian/count/` -> `{"count": int}`
- `GET /librarian/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Librarian[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /librarian/search/`; query `email` str (substring match), `name` str (substring match), `employeeId` str (substring match) -> `Librarian[]` (a JSON array)
- `GET /librarian/{librarian_id}/` -> `{"librarian": Librarian, "book_ids": int[]}` (the record is under `"librarian"`)
- `POST /librarian/`; body `LibrarianCreate` -> `{"librarian": Librarian, "book_ids": int[]}` (the record is under `"librarian"`)
- `POST /librarian/bulk/`; body `LibrarianCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /librarian/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /librarian/{librarian_id}/`; body `LibrarianCreate` -> `{"librarian": Librarian, "book_ids": int[]}` (the record is under `"librarian"`)
- `DELETE /librarian/{librarian_id}/` -> `Librarian` record
- `POST /librarian/{librarian_id}/managedBooks/{book_id}/` -> `{"message": str}`
- `DELETE /librarian/{librarian_id}/managedBooks/{book_id}/` -> `{"message": str}`
- `GET /librarian/{librarian_id}/managedBooks/` -> `{"librarian_id": id, "managedBooks_count": int, "managedBooks": Book[]}`

## Loan

- Primary key `id` (int); path parameter `loan_id` (int).
- Record (what reads return): `id` int, `dueDate` date, `loanDate` date, `returnDate` date | null, `book_id` int, `member_id` int
- `LoanCreate` (POST and PUT body; PUT replaces every field): `dueDate` (date, required), `loanDate` (date, required), `returnDate` (date, optional, nullable), `book` (int, required), `member` (int, required)
- `?detailed=true` adds: `book` Book | null, `member` Member | null

- `GET /loan/`; query `detailed` bool = false -> `Loan[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /loan/count/` -> `{"count": int}`
- `GET /loan/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Loan[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /loan/{loan_id}/` -> `{"loan": Loan}` (the record is under `"loan"`)
- `POST /loan/`; body `LoanCreate` -> `Loan` record
- `POST /loan/bulk/`; body `LoanCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /loan/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /loan/{loan_id}/`; body `LoanCreate` -> `Loan` record
- `DELETE /loan/{loan_id}/` -> `Loan` record
- `POST /loan/{loan_id}/return/` -> `Loan` record; records the return date (today) and puts the book's copy back on the shelf. Answers 409 when the loan was already returned.
- Lending rules (all refusals answer 409 and change nothing):
  - A member may have at most 3 loans that have not been returned (`returnDate` is null). Creating a loan, or editing one so that it counts as unreturned, is refused with 409 when the member already holds 3 such loans.
  - Creating a loan takes one copy off the book's `copiesAvailable`; returning the loan (a return date, or `POST /loan/{loan_id}/return/`) puts it back. Editing a loan to another book moves the copy; deleting an unreturned loan puts the copy back.
  - Creating a loan is refused with 409 when the book has no copy left (`copiesAvailable` is 0).

## Member

- Primary key `id` (int); path parameter `member_id` (int).
- Record (what reads return): `id` int, `membershipDate` date, `email` str, `name` str, `outstandingLoans` int (read-only), `maxOutstandingLoans` int (read-only), `remainingLoanQuota` int (read-only)
- `MemberCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `membershipDate` (date, required), `loans` (int[], optional, nullable)
- `?detailed=true` adds: `loans` Loan[]

- `GET /member/`; query `detailed` bool = false -> `Member[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /member/count/` -> `{"count": int}`
- `GET /member/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Member[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /member/search/`; query `email` str (substring match), `name` str (substring match) -> `Member[]` (a JSON array)
- `GET /member/{member_id}/` -> `{"member": Member, "loans_ids": int[]}` (the record is under `"member"`)
- `POST /member/`; body `MemberCreate` -> `{"member": Member, "loans_ids": int[]}` (the record is under `"member"`)
- `POST /member/bulk/`; body `MemberCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /member/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /member/{member_id}/`; body `MemberCreate` -> `{"member": Member, "loans_ids": int[]}` (the record is under `"member"`)
- `DELETE /member/{member_id}/` -> `Member` record
- `GET /member/{member_id}/loans/` -> `{"member_id": id, "loans_count": int, "loans": Loan[]}`
- `GET /member/{member_id}/loan-quota/` -> `{"member_id": id, "outstanding_loans": int, "max_outstanding_loans": int, "remaining_quota": int}`

## Person

- Primary key `id` (int); path parameter `person_id` (int). Abstract: no create.
- Record (what reads return): `id` int, `email` str, `name` str, `type` str | null
- `PersonCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required)

- `GET /person/` -> `Person[]` (a JSON array)
- `GET /person/count/` -> `{"count": int}`
- `GET /person/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Person[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /person/search/`; query `email` str (substring match), `name` str (substring match) -> `Person[]` (a JSON array)
- `GET /person/{person_id}/` -> `{"person": Person}` (the record is under `"person"`)
- `DELETE /person/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /person/{person_id}/`; body `PersonCreate` -> `Person` record
- `DELETE /person/{person_id}/` -> `Person` record

## System

- `GET /` -> `{"name": str, "version": str, "status": str}`
- `GET /health` -> `{"status": str, "timestamp": str, "database": str}`
- `GET /statistics` -> `{"<class>_count": int, ..., "total_entities": int}`
