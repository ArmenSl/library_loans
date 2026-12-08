import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Books: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-books" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#eef1f0",
              "color": "#1f2933"
            }}>
    <nav id="container_nav_2" className="assistant-nav-header" style={{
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
      <p id="text_2" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1f2933"}}>{"Library Loans Admin"}</p>
      <div id="Component_2" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_6" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_7" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(14, 92, 67, 0.1)",
            "color": "#0e5c43",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/books"); }} href="/books" {...{"data-navigate-to": "books"}}>{"Books"}</a>
        <a id="link_8" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/members"); }} href="/members" {...{"data-navigate-to": "members"}}>{"Members"}</a>
        <a id="link_9" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/loans"); }} href="/loans" {...{"data-navigate-to": "loans"}}>{"Loans"}</a>
        <a id="link_10" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/reservations"); }} href="/reservations" {...{"data-navigate-to": "reservations"}}>{"Reservations"}</a>
        <a id="link_11" style={{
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
    <main id="container_main_2" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_8" className="app-intro">
        <h1 id="h1_2">{"Books"}</h1>
        <p id="p_5" className="app-kicker">{"Collection management"}</p>
        <p id="p_6">{"Maintain titles, bibliographic details and available-copy counts."}</p>
        <div id="container_div_13" className="app-actions">
          <span id="span" className="app-chip">{"Use Add in the table to create a book"}</span>
        </div>
      </section>
      <section id="container_section_9" className="app-workspace">
        <h2 id="h2_6">{"Navigate"}</h2>
        <div id="container_div_14" className="app-rail">
          <div id="a_9" {...{"href": "/dashboard"}}>{"Dashboard"}</div>
          <div id="a_10" {...{"href": "/books", "aria-current": "page"}}>{"Books"}</div>
          <div id="a_11" {...{"href": "/members"}}>{"Members"}</div>
          <div id="a_12" {...{"href": "/loans"}}>{"Loans"}</div>
          <div id="a_32" {...{"href": "/reservations"}}>{"Reservations"}</div>
          <div id="a_13" {...{"href": "/librarians"}}>{"Librarians"}</div>
        </div>
      </section>
      <section id="container_section_10" className="app-feature">
        <h2 id="h2_7">{"Collection register"}</h2>
        <p id="p_7">{"Select a record to edit its details. Use the table controls to add or remove books."}</p>
      </section>
      <section id="container_section_11" className="app-workspace">
        <div id="container_div_15" className="ds-card">
          <TableBlock id="table-book-books" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Book inventory" options={{
              "showHeader": true,
              "stripedRows": false,
              "showPagination": true,
              "rowsPerPage": 5,
              "actionButtons": true,
              "columns": [
                {
                  "label": "Title",
                  "column_type": "field",
                  "field": "title",
                  "type": "str",
                  "required": true
                },
                {
                  "label": "Author",
                  "column_type": "field",
                  "field": "author",
                  "type": "str",
                  "required": true
                },
                {
                  "label": "ISBN",
                  "column_type": "field",
                  "field": "ISBN",
                  "type": "str",
                  "required": true
                },
                {
                  "label": "Publication year",
                  "column_type": "field",
                  "field": "publicationYear",
                  "type": "int",
                  "required": true
                },
                {
                  "label": "Genre",
                  "column_type": "field",
                  "field": "genre",
                  "type": "enum",
                  "options": ["novel", "science", "history", "children", "other"],
                  "defaultValue": "other",
                  "required": false
                },
                {
                  "label": "Copies available",
                  "column_type": "field",
                  "field": "copiesAvailable",
                  "type": "int",
                  "required": true
                }
              ],
              "formColumns": [
                {
                  "column_type": "field",
                  "field": "title",
                  "label": "title",
                  "type": "str",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "author",
                  "label": "author",
                  "type": "str",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "ISBN",
                  "label": "ISBN",
                  "type": "str",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "publicationYear",
                  "label": "publicationYear",
                  "type": "int",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "genre",
                  "label": "genre",
                  "type": "enum",
                  "options": ["novel", "science", "history", "children", "other"],
                  "required": false,
                  "defaultValue": "other",
                  "nullable": false
                },
                {
                  "column_type": "field",
                  "field": "copiesAvailable",
                  "label": "copiesAvailable",
                  "type": "int",
                  "required": true,
                  "defaultValue": null,
                  "nullable": false
                },
                {
                  "column_type": "lookup",
                  "path": "managers",
                  "field": "managers",
                  "lookup_field": "email",
                  "target_field": "id",
                  "target_type": "int",
                  "entity": "Librarian",
                  "type": "list",
                  "required": false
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
            }} dataBinding={{"entity": "Book", "endpoint": "/book/", "row_key_fields": ["id"]}} />
        </div>
      </section>
      <section id="container_section_12" className="app-note">
        <h2 id="h2_8">{"Working with availability"}</h2>
        <div id="container_div_16">
          <span id="span_2" style={{"marginRight": "0.25em"}}>{"Enter a whole number of zero or more for available copies. Review related lending records on the"}</span>
          <div id="a_14" {...{"href": "/loans"}}>{"Loans"}</div>
          <span id="span_3" style={{"marginLeft": "0.25em"}}>{"page before removing a title."}</span>
        </div>
      </section>
    </main>    </div>
  );
};

export default Books;
