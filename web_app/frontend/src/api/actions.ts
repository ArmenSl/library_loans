/**
 * The app's own action routes: the endpoints this library app adds to the
 * generated backend to carry out a lending rule.
 *
 * They live here rather than in `src/api/generated/client.ts`, because that
 * file is rewritten whenever the backend is regenerated; a call that the
 * generator does not know about belongs outside it. Every request still goes
 * through the generated `apiRequest`, so the app's axios defaults and error
 * handling apply exactly as they do to the generated calls.
 */
import { apiRequest } from "./generated/client";
import type * as T from "./generated/types";

/** The routes the library's lending rules need. */
export const loanActions = {
  /**
   * POST /loan/{loan_id}/return/: records the return of a loan.
   *
   * The backend sets the return date to today and puts the book's copy back on
   * the shelf, so the member's outstanding-loan count drops and the title
   * becomes available again. It answers 409 when the loan was already
   * returned.
   */
  returnLoan: (loan_id: number): Promise<T.Loan> =>
    apiRequest<T.Loan>("POST", `/loan/${encodeURIComponent(String(loan_id))}/return/`),
};

/** The loan quota of a member, as the backend counts it. */
export interface MemberLoanQuota {
  member_id: number;
  outstanding_loans: number;
  max_outstanding_loans: number;
  remaining_quota: number;
}

export const memberActions = {
  /** GET /member/{member_id}/loan-quota/: how many loans the member may still take. */
  loanQuota: (member_id: number): Promise<MemberLoanQuota> =>
    apiRequest<MemberLoanQuota>(
      "GET",
      `/member/${encodeURIComponent(String(member_id))}/loan-quota/`,
    ),
};

/** The routes a reservation needs to follow the library's lending rules. */
export const reservationActions = {
  /**
   * POST /reservation/{reservation_id}/cancel/: gives the reservation up.
   *
   * The backend frees the copy the reservation was holding and marks the
   * reservation cancelled.
   */
  cancel: (reservation_id: number): Promise<T.Reservation> =>
    apiRequest<T.Reservation>(
      "POST",
      `/reservation/${encodeURIComponent(String(reservation_id))}/cancel/`,
    ),
};
