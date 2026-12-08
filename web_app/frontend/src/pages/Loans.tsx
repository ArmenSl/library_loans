import React, { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";
import { ApiError } from "../api/generated/client";
import { loanActions } from "../api/actions";
import { notifyDataChanged } from "../components/runtime/dataVersion";

const Loans: React.FC = () => {
  const navigate = useNavigate();
  const [notice, setNotice] = useState<string | null>(null);
  const [noticeKind, setNoticeKind] = useState<"error" | "info">("info");

  /** Record a return: the copy goes back on the shelf and the loan is closed. */
  const returnLoan = useCallback(async (row: any) => {
    setNotice(null);
    try {
      await loanActions.returnLoan(row.id);
      notifyDataChanged();
      setNoticeKind("info");
      setNotice(`Loan ${row.id} was returned and its copy is back on the shelf.`);
    } catch (err) {
      setNoticeKind("error");
      setNotice(err instanceof ApiError ? err.message : "The loan could not be returned.");
    }
  }, []);

  const rowActions = [
    { label: "Return", onClick: returnLoan },
  ];

  return (
    <div id="page-loans" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#eef1f0",
              "color": "#1f2933"
            }}>
    <nav id="container_nav_4" className="assistant-nav-header" style={{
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
      <p id="text_4" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1f2933"}}>{"Library Loans Admin"}</p>
      <div id="Component_4" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_16" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_17" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/books"); }} href="/books" {...{"data-navigate-to": "books"}}>{"Books"}</a>
        <a id="link_18" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/members"); }} href="/members" {...{"data-navigate-to": "members"}}>{"Members"}</a>
        <a id="link_19" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(14, 92, 67, 0.1)",
            "color": "#0e5c43",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/loans"); }} href="/loans" {...{"data-navigate-to": "loans"}}>{"Loans"}</a>
        <a id="link_20" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/reservations"); }} href="/reservations" {...{"data-navigate-to": "reservations"}}>{"Reservations"}</a>
        <a id="link_21" style={{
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
    <main id="container_main_4" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_17" className="app-intro">
        <h1 id="h1_4">{"Loans"}</h1>
        <p id="p_11" className="app-kicker">{"Lending register"}</p>
        <p id="p_12">{"Record borrowing dates, due dates and returns alongside the associated member and book."}</p>
        <div id="container_div_20" className="app-actions">
          <span id="span_5" className="app-chip">{"Use Add in the table to record a loan"}</span>
        </div>
      </section>
      <section id="container_section_18" className="app-workspace">
        <h2 id="h2_11">{"Navigate"}</h2>
        <div id="container_div_21" className="app-rail">
          <div id="a_20" {...{"href": "/dashboard"}}>{"Dashboard"}</div>
          <div id="a_21" {...{"href": "/books"}}>{"Books"}</div>
          <div id="a_22" {...{"href": "/members"}}>{"Members"}</div>
          <div id="a_23" {...{"href": "/loans", "aria-current": "page"}}>{"Loans"}</div>
          <div id="a_32" {...{"href": "/reservations"}}>{"Reservations"}</div>
          <div id="a_24" {...{"href": "/librarians"}}>{"Librarians"}</div>
        </div>
      </section>
      <section id="container_section_19" className="app-feature">
        <h2 id="h2_12">{"Track each loan"}</h2>
        <p id="p_13">{"Consult the return-date column to distinguish loans awaiting return from completed loans."}</p>
      </section>
      {notice && (
        <section className="app-notice-error">
          <p className={noticeKind === "error" ? "ds-notice ds-notice-error" : "ds-notice"}>{notice}</p>
        </section>
      )}
      <section id="container_section_20" className="app-workspace">
        <div id="container_div_22" className="ds-card">
          <TableBlock id="table-loan-loans" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Loan records" options={{
              "showHeader": true,
              "stripedRows": false,
              "showPagination": true,
              "rowsPerPage": 5,
              "actionButtons": true,
              "columns": [
                {
                  "label": "Loan date",
                  "column_type": "field",
                  "field": "loanDate",
                  "type": "date",
                  "required": true
                },
                {
                  "label": "Due date",
                  "column_type": "field",
                  "field": "dueDate",
                  "type": "date",
                  "required": true
                },
                {
                  "label": "Return date",
                  "column_type": "field",
                  "field": "returnDate",
                  "type": "date",
                  "required": false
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
                  "field": "loanDate",
                  "label": "loanDate",
                  "type": "date",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "dueDate",
                  "label": "dueDate",
                  "type": "date",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "returnDate",
                  "label": "returnDate",
                  "type": "date",
                  "required": false,
                  "defaultValue": null,
                  "nullable": true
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
            }} dataBinding={{"entity": "Loan", "endpoint": "/loan/", "row_key_fields": ["id"]}} />
        </div>
      </section>
      <section id="container_section_21" className="app-note">
        <h2 id="h2_13">{"Return records"}</h2>
        <div id="container_div_23">
          <span id="span_6" style={{"marginRight": "0.25em"}}>{"A blank return date indicates that no return has been recorded. Select a loan in the table to edit its dates; consult"}</span>
          <div id="a_25" {...{"href": "/books"}}>{"Books"}</div>
          <span id="span_7" style={{"marginLeft": "0.25em"}}>{"for available copies."}</span>
        </div>
      </section>
    </main>    </div>
  );
};

export default Loans;
