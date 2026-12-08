<!-- besser:begin -->
## Working on this project

Built with [BESSER](https://github.com/BESSER-PEARL/BESSER). BESSER rewrites this section on every push; anything outside it is yours and stays.

- The model is `buml/diagrams.json`. Open it in the [BESSER editor](https://editor.besser-pearl.org), and change data structures there, not only in the code.
- Files named `.besser_*` are BESSER's run records. Do not edit them by hand.

### Recent work

- 2026-12-08: `Update the generated app with these model changes.`
- 2026-12-08: `A library loans app. Librarians manage books (title, author, ISBN, publication year, copies available), members (name, email, membership date) and loans (loan date, due date, return date; a loan links…`

### Still open when the last run ended

- Not checked: `Part of the app's screens could not be checked in a browser; the run's detailed report says what was not covered.`
- Not checked: `A planned change could not be confirmed as done: Show a Genre column on the Books table screen and a genre select field (novel/science/history/children/other) on the book create/edit forms.`
- Not checked: `A planned change could not be confirmed as done: Verify the Books screen lists all five Book attributes (title, author, ISBN, publication year, copies available) plus genre as columns.`
- Left out: `Add genre attribute to Book ORM model with 5-value vocabulary, default 'other', and a DB-level check constraint (Duplicate of checklist item 1)`
- Left out: `Carry genre through pydantic BookCreate and generated frontend types.ts Book/BookCreate/BookSearch (Duplicate of checklist item 2)`
- Left out: `Include genre in book router create/update/bulk-create/search responses and filters (Duplicate of checklist item 3)`
- Left out: `Show Genre column on the Books table screen and a genre select on create/edit forms (Duplicate of checklist item 4)`
- Left out: `Add migration/backfill so existing Book rows get genre='other' (Duplicate of checklist item 5)`
- and 1 more
<!-- besser:end -->
