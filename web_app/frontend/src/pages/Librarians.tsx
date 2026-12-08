import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Librarians: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-librarians" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#eef1f0",
              "color": "#1f2933"
            }}>
    <nav id="container_nav_5" className="assistant-nav-header" style={{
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
      <p id="text_5" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1f2933"}}>{"Library Loans Admin"}</p>
      <div id="Component_5" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_21" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_22" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/books"); }} href="/books" {...{"data-navigate-to": "books"}}>{"Books"}</a>
        <a id="link_23" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/members"); }} href="/members" {...{"data-navigate-to": "members"}}>{"Members"}</a>
        <a id="link_24" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/loans"); }} href="/loans" {...{"data-navigate-to": "loans"}}>{"Loans"}</a>
        <a id="link_25" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/reservations"); }} href="/reservations" {...{"data-navigate-to": "reservations"}}>{"Reservations"}</a>
        <a id="link_26" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(14, 92, 67, 0.1)",
            "color": "#0e5c43",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/librarians"); }} href="/librarians" {...{"data-navigate-to": "librarians"}}>{"Librarians"}</a>
      </div>
    </nav>
    <main id="container_main_5" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_22" className="app-intro">
        <h1 id="h1_5">{"Librarians"}</h1>
        <p id="p_14" className="app-kicker">{"Staff directory"}</p>
        <p id="p_15">{"Maintain staff names, contact details and employee identifiers."}</p>
        <div id="container_div_24" className="app-actions">
          <span id="span_8" className="app-chip">{"Use Add in the table to create a librarian"}</span>
        </div>
      </section>
      <section id="container_section_23" className="app-workspace">
        <h2 id="h2_14">{"Navigate"}</h2>
        <div id="container_div_25" className="app-rail">
          <div id="a_26" {...{"href": "/dashboard"}}>{"Dashboard"}</div>
          <div id="a_27" {...{"href": "/books"}}>{"Books"}</div>
          <div id="a_28" {...{"href": "/members"}}>{"Members"}</div>
          <div id="a_29" {...{"href": "/loans"}}>{"Loans"}</div>
          <div id="a_31" {...{"href": "/reservations"}}>{"Reservations"}</div>
          <div id="a_30" {...{"href": "/librarians", "aria-current": "page"}}>{"Librarians"}</div>
        </div>
      </section>
      <section id="container_section_24" className="app-feature">
        <h2 id="h2_15">{"Library staff"}</h2>
        <p id="p_16">{"Find librarian accounts and maintain the details associated with each employee."}</p>
      </section>
      <section id="container_section_25" className="app-workspace">
        <div id="container_div_26" className="ds-card">
          <TableBlock id="table-librarian-librarians" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Librarian directory" options={{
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
                  "label": "Employee id",
                  "column_type": "field",
                  "field": "employeeId",
                  "type": "str",
                  "required": true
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
                  "field": "employeeId",
                  "label": "employeeId",
                  "type": "str",
                  "required": false,
                  "defaultValue": null,
                  "nullable": true
                },
                {
                  "column_type": "lookup",
                  "path": "managedBooks",
                  "field": "managedBooks",
                  "lookup_field": "title",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Book",
                  "type": "list",
                  "required": false
                }
              ]
            }} dataBinding={{"entity": "Librarian", "endpoint": "/librarian/", "row_key_fields": ["id"]}} />
        </div>
      </section>
    </main>    </div>
  );
};

export default Librarians;
