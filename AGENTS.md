<!-- besser:begin -->
## Working on this project

Built with [BESSER](https://github.com/BESSER-PEARL/BESSER). BESSER rewrites this section on every push; anything outside it is yours and stays.

- The model is `buml/diagrams.json`. Open it in the [BESSER editor](https://editor.besser-pearl.org), and change data structures there, not only in the code.
- Files named `.besser_*` are BESSER's run records. Do not edit them by hand.

### Recent work

- 2026-12-08: `Update the generated app with these model changes.`
- 2026-12-08: `Update the generated app with these model changes.`
- 2026-12-08: `Update the generated app with these model changes.`
- 2026-12-08: `A library loans app. Librarians manage books (title, author, ISBN, publication year, copies available), members (name, email, membership date) and loans (loan date, due date, return date; a loan links…`

### Still open when the last run ended

- Not checked: `Part of the app's screens could not be checked in a browser; the run's detailed report says what was not covered.`
- Not checked: `A planned change could not be confirmed as done: Add a ReservationStatus enum column to the Reservation model with literals pending, fulfilled, cancelled and expose it in the Reservation create/update…`
- Not checked: `A planned change could not be confirmed as done: Show the reservation status vocabulary (pending/fulfilled/cancelled) as a select dropdown in the reservation form and filter by status in the reservati…`
- Not checked: `A planned change could not be confirmed as done: Add a reservations count/summary metric and link the reservation counts into the statistics endpoint in web_app/backend/main_api.py. (its files were ed…`
- Not checked: `A planned change could not be confirmed as done: Add reservationDate (date) to the Reservation SQLAlchemy model and persist it in create_reservation/update_reservation so every reservation records its…`
- Not checked: `A planned change could not be confirmed as done: Add mandatory member and book foreign keys to the Reservation SQLAlchemy model (Reservation.member_id Member, Reservation.book_id Book) so each…`
- Not checked: `A planned change could not be confirmed as done: Extend the Reservation router with search and join payload (get_reservation/loan_with_links style) returning member name and book title for the reserva…`
- Not checked: `A planned change could not be confirmed as done: Enforce that a member cannot hold two pending reservations for the same book and that a book cannot be reserved beyond its copiesAvailable, returning 4…`
- and 4 more
<!-- besser:end -->
