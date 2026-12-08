import React, { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";
import { ApiError } from "../api/generated/client";
import { reservationActions } from "../api/actions";
import { notifyDataChanged } from "../components/runtime/dataVersion";

/** The states a reservation may be in: the model's ReservationStatus vocabulary. */
const RESERVATION_STATUSES = ["pending", "fulfilled", "cancelled"];

const Reservations: React.FC = () => {
  const navigate = useNavigate();
  const [notice, setNotice] = useState<string | null>(null);
  const [noticeKind, setNoticeKind] = useState<"error" | "info">("info");

  /** Give a waiting reservation up: the backend frees the copy it held. */
  const cancelReservation = useCallback(async (row: any) => {
    setNotice(null);
    try {
      await reservationActions.cancel(row.id);
      notifyDataChanged();
      setNoticeKind("info");
      setNotice(`Reservation ${row.id} was cancelled and its copy returned to the shelf.`);
    } catch (err) {
      setNoticeKind("error");
      setNotice(err instanceof ApiError ? err.message : "The reservation could not be cancelled.");
    }
  }, []);

  const rowActions = [
    { label: "Cancel", onClick: cancelReservation },
  ];

  return (
    <div id="page-reservations" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#eef1f0",
              "color": "#1f2933"
            }}>
    <nav id="container_nav_reservations" className="assistant-nav-header" style={{
        "padding": "0 32px",
        "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
        "position": "sticky",
        "top": "0",
        "zIndex": 50,
        "display": "flex",
        "background": "#ffffff",
        "borderBottom": "1px solid #d3d9d6",
        "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
        "justifyContent": "space-between",
        "alignItems": "center",
        "minHeight": "64px"
      }}>
      <p id="text_reservations" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1f2933"}}>{"Library Loans Admin"}</p>
      <div id="Component_reservations" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_res_1" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_res_2" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/books"); }} href="/books" {...{"data-navigate-to": "books"}}>{"Books"}</a>
        <a id="link_res_3" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/members"); }} href="/members" {...{"data-navigate-to": "members"}}>{"Members"}</a>
        <a id="link_res_4" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/loans"); }} href="/loans" {...{"data-navigate-to": "loans"}}>{"Loans"}</a>
        <a id="link_res_5" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(14, 92, 67, 0.1)",
            "color": "#0e5c43",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/reservations"); }} href="/reservations" {...{"data-navigate-to": "reservations"}}>{"Reservations"}</a>
        <a id="link_res_6" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/librarians"); }} href="/librarians" {...{"data-navigate-to": "librarians"}}>{"Librarians"}</a>
      </div>
    </nav>
    <main id="container_main_reservations" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_res_intro" className="app-intro">
        <h1 id="h1_reservations">{"Reservations"}</h1>
        <p id="p_res_kicker" className="app-kicker">{"Reservation register"}</p>
        <p id="p_res_intro">{"Record the titles members wait for, with the date they asked and the state of every request."}</p>
        <div id="container_div_res_actions" className="app-actions">
          <span id="span_res_chip" className="app-chip">{"Use Add in the table to create a reservation"}</span>
        </div>
      </section>
      <section id="container_section_res_nav" className="app-workspace">
        <h2 id="h2_res_nav">{"Navigate"}</h2>
        <div id="container_div_res_rail" className="app-rail">
          <div id="a_res_dashboard" {...{"href": "/dashboard"}}>{"Dashboard"}</div>
          <div id="a_res_books" {...{"href": "/books"}}>{"Books"}</div>
          <div id="a_res_members" {...{"href": "/members"}}>{"Members"}</div>
          <div id="a_res_loans" {...{"href": "/loans"}}>{"Loans"}</div>
          <div id="a_res_reservations" {...{"href": "/reservations", "aria-current": "page"}}>{"Reservations"}</div>
          <div id="a_res_librarians" {...{"href": "/librarians"}}>{"Librarians"}</div>
        </div>
      </section>
      <section id="container_section_res_feature" className="app-feature">
        <h2 id="h2_res_feature">{"Reservation states"}</h2>
        <p id="p_res_states">{"A reservation waits for its title (pending), is handed over (fulfilled) or is given up (cancelled). Filter the status column to see one state at a time."}</p>
      </section>
      {notice && (
        <section className="app-notice-error">
          <p className={noticeKind === "error" ? "ds-notice ds-notice-error" : "ds-notice"}>{notice}</p>
        </section>
      )}
      <section id="container_section_res_table" className="app-workspace">
        <div id="container_div_res_table" className="ds-card">
          <TableBlock id="table-reservation-reservations" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Reservation records" options={{
              "showHeader": true,
              "stripedRows": false,
              "showPagination": true,
              "rowsPerPage": 5,
              "actionButtons": true,
              "emptyText": "No reservations yet. Use Add to let a member wait for a title.",
              "columns": [
                {
                  "label": "Reservation date",
                  "column_type": "field",
                  "field": "reservationDate",
                  "type": "date",
                  "required": true
                },
                {
                  "label": "Status",
                  "column_type": "field",
                  "field": "status",
                  "type": "enum",
                  "options": RESERVATION_STATUSES,
                  "defaultValue": "pending",
                  "required": true
                },
                {
                  "label": "Member",
                  "column_type": "lookup",
                  "path": "member",
                  "field": "member",
                  "lookup_field": "name",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Member",
                  "type": "str"
                },
                {
                  "label": "Book",
                  "column_type": "lookup",
                  "path": "book",
                  "field": "book",
                  "lookup_field": "title",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Book",
                  "type": "str"
                }
              ],
              "formColumns": [
                {
                  "column_type": "field",
                  "field": "reservationDate",
                  "label": "reservationDate",
                  "type": "date",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "status",
                  "label": "status",
                  "type": "enum",
                  "options": RESERVATION_STATUSES,
                  "required": true,
                  "defaultValue": "pending",
                  "nullable": false
                },
                {
                  "column_type": "lookup",
                  "path": "member",
                  "field": "member",
                  "lookup_field": "name",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Member",
                  "type": "str",
                  "required": true
                },
                {
                  "column_type": "lookup",
                  "path": "book",
                  "field": "book",
                  "lookup_field": "title",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Book",
                  "type": "str",
                  "required": true
                }
              ],
              "rowActions": rowActions
            }} dataBinding={{"entity": "Reservation", "endpoint": "/reservation/", "row_key_fields": ["id"]}} />
        </div>
      </section>
    </main>    </div>
  );
};

export default Reservations;
