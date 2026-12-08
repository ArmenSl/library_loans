import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Members: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-members" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#eef1f0",
              "color": "#1f2933"
            }}>
    <nav id="container_nav_3" className="assistant-nav-header" style={{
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
      <p id="text_3" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1f2933"}}>{"Library Loans Admin"}</p>
      <div id="Component_3" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_11" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_12" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/books"); }} href="/books" {...{"data-navigate-to": "books"}}>{"Books"}</a>
        <a id="link_13" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(14, 92, 67, 0.1)",
            "color": "#0e5c43",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/members"); }} href="/members" {...{"data-navigate-to": "members"}}>{"Members"}</a>
        <a id="link_14" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/loans"); }} href="/loans" {...{"data-navigate-to": "loans"}}>{"Loans"}</a>
        <a id="link_15" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/reservations"); }} href="/reservations" {...{"data-navigate-to": "reservations"}}>{"Reservations"}</a>
        <a id="link_16" style={{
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
    <main id="container_main_3" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_13" className="app-intro">
        <h1 id="h1_3">{"Members"}</h1>
        <p id="p_8" className="app-kicker">{"Membership register"}</p>
        <p id="p_9">{"Keep contact details and membership dates together in one searchable table."}</p>
        <div id="container_div_17" className="app-actions">
          <span id="span_4" className="app-chip">{"Use Add in the table to create a member"}</span>
        </div>
      </section>
      <section id="container_section_14" className="app-workspace">
        <h2 id="h2_9">{"Navigate"}</h2>
        <div id="container_div_18" className="app-rail">
          <div id="a_15" {...{"href": "/dashboard"}}>{"Dashboard"}</div>
          <div id="a_16" {...{"href": "/books"}}>{"Books"}</div>
          <div id="a_17" {...{"href": "/members", "aria-current": "page"}}>{"Members"}</div>
          <div id="a_18" {...{"href": "/loans"}}>{"Loans"}</div>
          <div id="a_32" {...{"href": "/reservations"}}>{"Reservations"}</div>
          <div id="a_19" {...{"href": "/librarians"}}>{"Librarians"}</div>
        </div>
      </section>
      <section id="container_section_15" className="app-feature">
        <h2 id="h2_10">{"Membership records"}</h2>
        <p id="p_10">{"Add members or select an existing entry to update its contact information."}</p>
      </section>
      <section id="container_section_16" className="app-workspace">
        <div id="container_div_19" className="ds-card">
          <TableBlock id="table-member-members" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Member directory" options={{
              "showHeader": true,
              "stripedRows": false,
              "showPagination": true,
              "rowsPerPage": 5,
              "actionButtons": true,
              "columns": [
                {
                  "label": "Name",
                  "column_type": "field",
                  "field": "name",
                  "type": "str",
                  "required": true
                },
                {
                  "label": "Email",
                  "column_type": "field",
                  "field": "email",
                  "type": "str",
                  "required": true
                },
                {
                  "label": "Membership date",
                  "column_type": "field",
                  "field": "membershipDate",
                  "type": "date",
                  "required": true
                },
                {
                  "label": "Loans out",
                  "column_type": "field",
                  "field": "outstandingLoans",
                  "type": "int",
                  "readOnly": true
                },
                {
                  "label": "Remaining quota",
                  "column_type": "field",
                  "field": "remainingLoanQuota",
                  "type": "int",
                  "readOnly": true
                }
              ],
              "formColumns": [
                {
                  "column_type": "field",
                  "field": "name",
                  "label": "name",
                  "type": "str",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "email",
                  "label": "email",
                  "type": "str",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "membershipDate",
                  "label": "membershipDate",
                  "type": "date",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "lookup",
                  "path": "loans",
                  "field": "loans",
                  "lookup_field": "loanDate",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Loan",
                  "type": "list",
                  "required": false
                }
              ]
            }} dataBinding={{"entity": "Member", "endpoint": "/member/", "row_key_fields": ["id"]}} />
        </div>
      </section>
    </main>    </div>
  );
};

export default Members;
