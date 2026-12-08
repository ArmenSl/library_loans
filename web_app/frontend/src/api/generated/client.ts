// The typed client of the backend API, generated from the domain model "Class_Diagram".
// The backend generated with every HTTP method (as the web app generator does) serves exactly these
// routes; its api_contract.json and API.md describe them. Regenerating rewrites this file: put your
// own calls elsewhere.
//
// Every function returns the plain value: a record, an array of records, a count. The
// backend's wrappers (`{"task": ..., "tag_ids": [...]}`, `{"tags_count": ..., "tags": [...]}`,
// `{"params": {...}}`) never reach the caller. Every failure is thrown as one ApiError.
// Requests go through axios, so the app's axios defaults and interceptors apply to them.
//
// The names this file fixes start with "api"/"Api"/"API" and never end in "Api"; the objects
// generated per class end in "Api" (`taskApi`), so no class name can collide with them.
import axios from "axios";
import type * as T from "./types";

/** The backend's address (VITE_API_URL, without a trailing slash): the one place it is defined. */
export const API_BASE_URL: string = String(import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/+$/, "");

/** GET /<class>/paginated/. */
export interface ApiPage<Item> {
  total: number;
  skip: number;
  limit: number;
  data: Item[];
}

/** POST /<class>/bulk/. */
export interface ApiBulkCreateResult<Id> {
  created_count: number;
  created_ids: Id[];
  message: string;
}

/** DELETE /<class>/bulk/. */
export interface ApiBulkDeleteResult<Id> {
  deleted_count: number;
  not_found: Id[];
  message: string;
}

/** What a method route returns: its result and anything it printed. */
export interface ApiMethodResult<Result> {
  result: Result;
  output: string | null;
}

/**
 * A failed request. `status` is the HTTP status (0 when the backend was not reached),
 * `message` what to show the user, `fields` the message per invalid body field (422),
 * `body` the response body as the backend sent it.
 */
export class ApiError extends Error {
  status: number;
  fields: Record<string, string>;
  body: unknown;

  constructor(status: number, message: string, fields: Record<string, string> = {}, body: unknown = null) {
    super(message);
    Object.setPrototypeOf(this, ApiError.prototype);
    this.name = "ApiError";
    this.status = status;
    this.fields = fields;
    this.body = body;
  }
}

const apiDescribe = (value: unknown): string => (typeof value === "string" ? value : JSON.stringify(value));

/** Every error body the backend sends: {error, message, detail}, FastAPI's 422 {detail: [...]}, plain text. */
const apiErrorFromResponse = (status: number, body: unknown): ApiError => {
  const data = (body && typeof body === "object" ? body : {}) as Record<string, any>;
  const detail = data.detail;
  if (Array.isArray(detail)) {
    const fields: Record<string, string> = {};
    const parts = detail.map((item: any) => {
      const field = Array.isArray(item?.loc) && item.loc.length ? String(item.loc[item.loc.length - 1]) : "field";
      fields[field] = String(item?.msg ?? "invalid");
      return `${field}: ${fields[field]}`;
    });
    return new ApiError(status, parts.join("; "), fields, body);
  }
  if (detail !== undefined && detail !== null && detail !== "") {
    const message = typeof detail === "object" && typeof detail.message === "string" ? detail.message : apiDescribe(detail);
    return new ApiError(status, message, {}, body);
  }
  if (typeof data.message === "string" && data.message) return new ApiError(status, data.message, {}, body);
  if (typeof body === "string" && body) return new ApiError(status, body, {}, body);
  return new ApiError(status, `Request failed with status ${status}`, {}, body);
};

/** A path joined to API_BASE_URL (an http(s) URL is kept as it is), with its query parameters. */
export const apiUrl = (path: string, query?: object): string => {
  const joined = /^https?:\/\//i.test(path) ? path : API_BASE_URL + (path.startsWith("/") ? path : `/${path}`);
  const params = Object.entries(query || {})
    .filter(([, value]) => value !== undefined && value !== null && value !== "")
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`);
  if (!params.length) return joined;
  return joined + (joined.includes("?") ? "&" : "?") + params.join("&");
};

/** One request to the backend: the response body, or an ApiError. */
export async function apiRequest<R>(method: string, path: string, options: { query?: object; body?: unknown } = {}): Promise<R> {
  try {
    const response = await axios.request<R>({ method, url: apiUrl(path, options.query), data: options.body });
    return response.data;
  } catch (err) {
    if (!axios.isAxiosError(err)) throw err;
    if (err.response) throw apiErrorFromResponse(err.response.status, err.response.data);
    throw new ApiError(0, "Network error. Please try again.", {}, err);
  }
}

const apiSegment = (value: string | number): string => encodeURIComponent(String(value));

/** The Book routes (/book/). */
export const bookApi = {
  /** GET /book/ */
  list: (): Promise<T.Book[]> => apiRequest<T.Book[]>("GET", "/book/"),
  /** GET /book/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.BookDetailed[]> =>
    apiRequest<T.BookDetailed[]>("GET", "/book/", { query: { detailed: true } }),
  /** GET /book/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/book/count/")).count,
  /** GET /book/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Book>> =>
    apiRequest<ApiPage<T.Book>>("GET", "/book/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /book/search/ */
  search: (filters: T.BookSearch): Promise<T.Book[]> =>
    apiRequest<T.Book[]>("GET", "/book/search/", { query: filters }),
  /** GET /book/{book_id}/ */
  get: async (book_id: number): Promise<T.Book> =>
    (await apiRequest<{ book: T.Book }>("GET", `/book/${apiSegment(book_id)}/`)).book,
  /** POST /book/ */
  create: async (body: T.BookCreate): Promise<T.Book> =>
    (await apiRequest<{ book: T.Book }>("POST", `/book/`, { body })).book,
  /** POST /book/bulk/ */
  bulkCreate: (items: T.BookCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/book/bulk/", { body: items }),
  /** PUT /book/{book_id}/: replaces every field. */
  update: async (book_id: number, body: T.BookCreate): Promise<T.Book> =>
    (await apiRequest<{ book: T.Book }>("PUT", `/book/${apiSegment(book_id)}/`, { body })).book,
  /** DELETE /book/{book_id}/: returns the deleted record. */
  delete: (book_id: number): Promise<T.Book> =>
    apiRequest<T.Book>("DELETE", `/book/${apiSegment(book_id)}/`),
  /** DELETE /book/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/book/bulk/", { body: ids }),
  relations: {
    managers: {
      /** GET /book/{book_id}/managers/: the related Librarian records. */
      list: async (book_id: number): Promise<T.Librarian[]> =>
        (await apiRequest<{ managers: T.Librarian[] }>("GET", `/book/${apiSegment(book_id)}/managers/`)).managers,
      /** POST /book/{book_id}/managers/{librarian_id}/ */
      add: async (book_id: number, librarian_id: number): Promise<void> => {
        await apiRequest("POST", `/book/${apiSegment(book_id)}/managers/${apiSegment(librarian_id)}/`);
      },
      /** DELETE /book/{book_id}/managers/{librarian_id}/ */
      remove: async (book_id: number, librarian_id: number): Promise<void> => {
        await apiRequest("DELETE", `/book/${apiSegment(book_id)}/managers/${apiSegment(librarian_id)}/`);
      },
    },
    loans: {
      /** GET /book/{book_id}/loans/: the related Loan records. */
      list: async (book_id: number): Promise<T.Loan[]> =>
        (await apiRequest<{ loans: T.Loan[] }>("GET", `/book/${apiSegment(book_id)}/loans/`)).loans,
    },
    reservation: {
      /** GET /book/{book_id}/reservation/: the related Reservation records. */
      list: async (book_id: number): Promise<T.Reservation[]> =>
        (await apiRequest<{ reservation: T.Reservation[] }>("GET", `/book/${apiSegment(book_id)}/reservation/`)).reservation,
    },
  },
};

/** The Librarian routes (/librarian/). */
export const librarianApi = {
  /** GET /librarian/ */
  list: (): Promise<T.Librarian[]> => apiRequest<T.Librarian[]>("GET", "/librarian/"),
  /** GET /librarian/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.LibrarianDetailed[]> =>
    apiRequest<T.LibrarianDetailed[]>("GET", "/librarian/", { query: { detailed: true } }),
  /** GET /librarian/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/librarian/count/")).count,
  /** GET /librarian/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Librarian>> =>
    apiRequest<ApiPage<T.Librarian>>("GET", "/librarian/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /librarian/search/ */
  search: (filters: T.LibrarianSearch): Promise<T.Librarian[]> =>
    apiRequest<T.Librarian[]>("GET", "/librarian/search/", { query: filters }),
  /** GET /librarian/{librarian_id}/ */
  get: async (librarian_id: number): Promise<T.Librarian> =>
    (await apiRequest<{ librarian: T.Librarian }>("GET", `/librarian/${apiSegment(librarian_id)}/`)).librarian,
  /** POST /librarian/ */
  create: async (body: T.LibrarianCreate): Promise<T.Librarian> =>
    (await apiRequest<{ librarian: T.Librarian }>("POST", `/librarian/`, { body })).librarian,
  /** POST /librarian/bulk/ */
  bulkCreate: (items: T.LibrarianCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/librarian/bulk/", { body: items }),
  /** PUT /librarian/{librarian_id}/: replaces every field. */
  update: async (librarian_id: number, body: T.LibrarianCreate): Promise<T.Librarian> =>
    (await apiRequest<{ librarian: T.Librarian }>("PUT", `/librarian/${apiSegment(librarian_id)}/`, { body })).librarian,
  /** DELETE /librarian/{librarian_id}/: returns the deleted record. */
  delete: (librarian_id: number): Promise<T.Librarian> =>
    apiRequest<T.Librarian>("DELETE", `/librarian/${apiSegment(librarian_id)}/`),
  /** DELETE /librarian/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/librarian/bulk/", { body: ids }),
  relations: {
    managedBooks: {
      /** GET /librarian/{librarian_id}/managedBooks/: the related Book records. */
      list: async (librarian_id: number): Promise<T.Book[]> =>
        (await apiRequest<{ managedBooks: T.Book[] }>("GET", `/librarian/${apiSegment(librarian_id)}/managedBooks/`)).managedBooks,
      /** POST /librarian/{librarian_id}/managedBooks/{book_id}/ */
      add: async (librarian_id: number, book_id: number): Promise<void> => {
        await apiRequest("POST", `/librarian/${apiSegment(librarian_id)}/managedBooks/${apiSegment(book_id)}/`);
      },
      /** DELETE /librarian/{librarian_id}/managedBooks/{book_id}/ */
      remove: async (librarian_id: number, book_id: number): Promise<void> => {
        await apiRequest("DELETE", `/librarian/${apiSegment(librarian_id)}/managedBooks/${apiSegment(book_id)}/`);
      },
    },
  },
};

/** The Loan routes (/loan/). */
export const loanApi = {
  /** GET /loan/ */
  list: (): Promise<T.Loan[]> => apiRequest<T.Loan[]>("GET", "/loan/"),
  /** GET /loan/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.LoanDetailed[]> =>
    apiRequest<T.LoanDetailed[]>("GET", "/loan/", { query: { detailed: true } }),
  /** GET /loan/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/loan/count/")).count,
  /** GET /loan/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Loan>> =>
    apiRequest<ApiPage<T.Loan>>("GET", "/loan/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /loan/{loan_id}/ */
  get: async (loan_id: number): Promise<T.Loan> =>
    (await apiRequest<{ loan: T.Loan }>("GET", `/loan/${apiSegment(loan_id)}/`)).loan,
  /** POST /loan/ */
  create: async (body: T.LoanCreate): Promise<T.Loan> =>
    apiRequest<T.Loan>("POST", `/loan/`, { body }),
  /** POST /loan/bulk/ */
  bulkCreate: (items: T.LoanCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/loan/bulk/", { body: items }),
  /** PUT /loan/{loan_id}/: replaces every field. */
  update: async (loan_id: number, body: T.LoanCreate): Promise<T.Loan> =>
    apiRequest<T.Loan>("PUT", `/loan/${apiSegment(loan_id)}/`, { body }),
  /** DELETE /loan/{loan_id}/: returns the deleted record. */
  delete: (loan_id: number): Promise<T.Loan> =>
    apiRequest<T.Loan>("DELETE", `/loan/${apiSegment(loan_id)}/`),
  /** DELETE /loan/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/loan/bulk/", { body: ids }),
};

/** The Member routes (/member/). */
export const memberApi = {
  /** GET /member/ */
  list: (): Promise<T.Member[]> => apiRequest<T.Member[]>("GET", "/member/"),
  /** GET /member/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.MemberDetailed[]> =>
    apiRequest<T.MemberDetailed[]>("GET", "/member/", { query: { detailed: true } }),
  /** GET /member/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/member/count/")).count,
  /** GET /member/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Member>> =>
    apiRequest<ApiPage<T.Member>>("GET", "/member/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /member/search/ */
  search: (filters: T.MemberSearch): Promise<T.Member[]> =>
    apiRequest<T.Member[]>("GET", "/member/search/", { query: filters }),
  /** GET /member/{member_id}/ */
  get: async (member_id: number): Promise<T.Member> =>
    (await apiRequest<{ member: T.Member }>("GET", `/member/${apiSegment(member_id)}/`)).member,
  /** POST /member/ */
  create: async (body: T.MemberCreate): Promise<T.Member> =>
    (await apiRequest<{ member: T.Member }>("POST", `/member/`, { body })).member,
  /** POST /member/bulk/ */
  bulkCreate: (items: T.MemberCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/member/bulk/", { body: items }),
  /** PUT /member/{member_id}/: replaces every field. */
  update: async (member_id: number, body: T.MemberCreate): Promise<T.Member> =>
    (await apiRequest<{ member: T.Member }>("PUT", `/member/${apiSegment(member_id)}/`, { body })).member,
  /** DELETE /member/{member_id}/: returns the deleted record. */
  delete: (member_id: number): Promise<T.Member> =>
    apiRequest<T.Member>("DELETE", `/member/${apiSegment(member_id)}/`),
  /** DELETE /member/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/member/bulk/", { body: ids }),
  relations: {
    loans: {
      /** GET /member/{member_id}/loans/: the related Loan records. */
      list: async (member_id: number): Promise<T.Loan[]> =>
        (await apiRequest<{ loans: T.Loan[] }>("GET", `/member/${apiSegment(member_id)}/loans/`)).loans,
    },
    reservation: {
      /** GET /member/{member_id}/reservation/: the related Reservation records. */
      list: async (member_id: number): Promise<T.Reservation[]> =>
        (await apiRequest<{ reservation: T.Reservation[] }>("GET", `/member/${apiSegment(member_id)}/reservation/`)).reservation,
    },
  },
};

/** The Person routes (/person/). */
export const personApi = {
  /** GET /person/ */
  list: (): Promise<T.Person[]> => apiRequest<T.Person[]>("GET", "/person/"),
  /** GET /person/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/person/count/")).count,
  /** GET /person/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Person>> =>
    apiRequest<ApiPage<T.Person>>("GET", "/person/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /person/search/ */
  search: (filters: T.PersonSearch): Promise<T.Person[]> =>
    apiRequest<T.Person[]>("GET", "/person/search/", { query: filters }),
  /** GET /person/{person_id}/ */
  get: async (person_id: number): Promise<T.Person> =>
    (await apiRequest<{ person: T.Person }>("GET", `/person/${apiSegment(person_id)}/`)).person,
  /** PUT /person/{person_id}/: replaces every field. */
  update: async (person_id: number, body: T.PersonCreate): Promise<T.Person> =>
    apiRequest<T.Person>("PUT", `/person/${apiSegment(person_id)}/`, { body }),
  /** DELETE /person/{person_id}/: returns the deleted record. */
  delete: (person_id: number): Promise<T.Person> =>
    apiRequest<T.Person>("DELETE", `/person/${apiSegment(person_id)}/`),
  /** DELETE /person/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/person/bulk/", { body: ids }),
};

/** The Reservation routes (/reservation/). */
export const reservationApi = {
  /** GET /reservation/ */
  list: (): Promise<T.Reservation[]> => apiRequest<T.Reservation[]>("GET", "/reservation/"),
  /** GET /reservation/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.ReservationDetailed[]> =>
    apiRequest<T.ReservationDetailed[]>("GET", "/reservation/", { query: { detailed: true } }),
  /** GET /reservation/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/reservation/count/")).count,
  /** GET /reservation/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Reservation>> =>
    apiRequest<ApiPage<T.Reservation>>("GET", "/reservation/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /reservation/search/ */
  search: (filters: T.ReservationSearch): Promise<T.Reservation[]> =>
    apiRequest<T.Reservation[]>("GET", "/reservation/search/", { query: filters }),
  /** GET /reservation/{reservation_id}/ */
  get: async (reservation_id: number): Promise<T.Reservation> =>
    (await apiRequest<{ reservation: T.Reservation }>("GET", `/reservation/${apiSegment(reservation_id)}/`)).reservation,
  /** POST /reservation/ */
  create: async (body: T.ReservationCreate): Promise<T.Reservation> =>
    apiRequest<T.Reservation>("POST", `/reservation/`, { body }),
  /** POST /reservation/bulk/ */
  bulkCreate: (items: T.ReservationCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/reservation/bulk/", { body: items }),
  /** PUT /reservation/{reservation_id}/: replaces every field. */
  update: async (reservation_id: number, body: T.ReservationCreate): Promise<T.Reservation> =>
    apiRequest<T.Reservation>("PUT", `/reservation/${apiSegment(reservation_id)}/`, { body }),
  /** DELETE /reservation/{reservation_id}/: returns the deleted record. */
  delete: (reservation_id: number): Promise<T.Reservation> =>
    apiRequest<T.Reservation>("DELETE", `/reservation/${apiSegment(reservation_id)}/`),
  /** DELETE /reservation/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/reservation/bulk/", { body: ids }),
  /** POST /reservation/{reservation_id}/cancel/: gives the reservation up. */
  cancel: (reservation_id: number): Promise<T.Reservation> =>
    apiRequest<T.Reservation>("POST", `/reservation/${apiSegment(reservation_id)}/cancel/`),
};

/** The routes every generated backend has. */
export const apiSystem = {
  /** GET / */
  root: (): Promise<{ name: string; version: string; status: string }> => apiRequest("GET", "/"),
  /** GET /health */
  health: (): Promise<{ status: string; timestamp: string; database: string }> => apiRequest("GET", "/health"),
  /** GET /statistics: `<class>_count` per class and `total_entities`. */
  statistics: (): Promise<Record<string, number>> => apiRequest("GET", "/statistics"),
};