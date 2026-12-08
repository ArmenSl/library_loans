import React from "react";
import { useNavigate } from "react-router-dom";
import { ChartBlock } from "../components/runtime/ChartBlock";
import { TableBlock } from "../components/runtime/TableBlock";
import { MetricCardBlock } from "../components/runtime/MetricCardBlock";

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-dashboard" style={{
    "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
    "minHeight": "100vh",
    "background": "#eef1f0",
    "color": "#1f2933"
  }}>
    <nav id="container_nav" className="assistant-nav-header" style={{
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
      <p id="text" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#1f2933"}}>{"Library Loans Admin"}</p>
      <div id="Component" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(14, 92, 67, 0.1)",
            "color": "#0e5c43",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_2" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/books"); }} href="/books" {...{"data-navigate-to": "books"}}>{"Books"}</a>
        <a id="link_3" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/members"); }} href="/members" {...{"data-navigate-to": "members"}}>{"Members"}</a>
        <a id="link_4" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/loans"); }} href="/loans" {...{"data-navigate-to": "loans"}}>{"Loans"}</a>
        <a id="link_5" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#5f6c66",
            "borderRadius": "4px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/reservations"); }} href="/reservations" {...{"data-navigate-to": "reservations"}}>{"Reservations"}</a>
        <a id="link_6" style={{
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
    <main id="container_main" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section" className="app-intro">
        <h1 id="h1">{"Library Loans Admin"}</h1>
        <p id="p" className="app-kicker">{"Operations overview"}</p>
        <p id="p_2">{"Review the collection, membership and lending activity from one workspace."}</p>
        <div id="container_div" className="app-actions">
          <div id="a" className="app-action" {...{"href": "/loans"}}>{"Record loan"}</div>
          <div id="a_2" className="app-action app-action-secondary" {...{"href": "/books"}}>{"Manage books"}</div>
          <div id="a_3" className="app-action app-action-secondary" {...{"href": "/members"}}>{"Manage members"}</div>
          <div id="a_32" className="app-action app-action-secondary" {...{"href": "/reservations"}}>{"Manage reservations"}</div>
        </div>
      </section>
      <section id="container_section_2" className="app-workspace">
        <h2 id="h2">{"Workspace"}</h2>
        <div id="container_div_2" className="app-layout">
          <div id="container_div_3" className="app-rail">
            <div id="a_4" {...{"href": "/dashboard", "aria-current": "page"}}>{"Dashboard"}</div>
            <div id="a_5" {...{"href": "/books"}}>{"Books"}</div>
            <div id="a_6" {...{"href": "/members"}}>{"Members"}</div>
            <div id="a_7" {...{"href": "/loans"}}>{"Loans"}</div>
            <div id="a_8" {...{"href": "/reservations"}}>{"Reservations"}</div>
            <div id="a_31" {...{"href": "/librarians"}}>{"Librarians"}</div>
          </div>
          <div id="container_div_4" className="app-panel">
            <p id="p_3">{"Use the navigation to open a record table and manage its entries."}</p>
          </div>
        </div>
      </section>
      <section id="container_section_3" className="app-feature">
        <h2 id="h2_2">{"Lending at a glance"}</h2>
        <p id="p_4">{"Collection and loan figures below are drawn from the library records."}</p>
      </section>
      <section id="container_section_4" className="ds-section">
        <div id="container_div_5" className="ds-grid-2">
          <div id="container_div_6" className="app-workspace">
            <h2 id="h2_3">{"Books in the collection"}</h2>
            <div id="container_div_7" className="ds-card">
              <MetricCardBlock id="metric_card" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Book records",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Book", "endpoint": "/book/", "row_key_fields": ["id"], "aggregation": "count"}} />
            </div>
          </div>
          <div id="container_div_8" className="app-workspace">
            <h2 id="h2_4">{"Registered members"}</h2>
            <div id="container_div_9" className="ds-card">
              <MetricCardBlock id="metric_card_2" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Members",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Member", "endpoint": "/member/", "row_key_fields": ["id"], "aggregation": "count"}} />
            </div>
          </div>
          <div id="container_div_32" className="app-workspace">
            <h2 id="h2_32">{"Reservations"}</h2>
            <div id="container_div_33" className="ds-card">
              <MetricCardBlock id="metric_card_reservations" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Reservations",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Reservation", "endpoint": "/reservation/", "row_key_fields": ["id"], "aggregation": "count"}} />
            </div>
          </div>
        </div>
      </section>
      <section id="container_section_5" className="app-workspace">
        <div id="container_div_10" className="ds-card">
          <ChartBlock id="Available_copies_by_publication_year" className="bar-chart-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "400px", "borderRadius": "12px"}} chartType="bar-chart" title="Available copies by publication year" color="#3498db" chart={{
              "barWidth": 30,
              "orientation": "vertical",
              "showGrid": true,
              "showLegend": true,
              "showTooltip": true,
              "stacked": false,
              "animate": true,
              "legendPosition": "top",
              "gridColor": "#e0e0e0",
              "barGap": 4
            }} series={[
              {
                "name": "Copies_available",
                "label": "Copies available",
                "color": "#3498db",
                "dataSource": "book",
                "endpoint": "/book/",
                "labelField": "publicationYear",
                "dataField": "copiesAvailable",
                "aggregation": "sum"
              }
            ]} />
        </div>
      </section>
      <section id="container_section_6" className="app-workspace">
        <div id="container_div_11" className="ds-card">
          <ChartBlock id="Loans_by_due_date" className="line-chart-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "400px", "borderRadius": "12px"}} chartType="line-chart" title="Loans by due date" color="#4CAF50" chart={{
              "lineWidth": 2,
              "curveType": "monotone",
              "showGrid": true,
              "showLegend": true,
              "showTooltip": true,
              "animate": true,
              "legendPosition": "top",
              "gridColor": "#e0e0e0",
              "dotSize": 5
            }} series={[
              {
                "name": "Loans_by_due_date",
                "label": "Loans by due date",
                "color": "#3498db",
                "dataSource": "loan",
                "endpoint": "/loan/",
                "labelField": "dueDate",
                "aggregation": "count"
              }
            ]} />
        </div>
      </section>
      <section id="container_section_7" className="app-workspace">
        <h2 id="h2_5">{"Loan register"}</h2>
        <div id="container_div_12" className="ds-card">
          <TableBlock id="table-loan-dashboard" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Loan register overview" options={{
              "showHeader": true,
              "stripedRows": false,
              "showPagination": true,
              "rowsPerPage": 5,
              "actionButtons": false,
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
                  "required": true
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
                  "lookup_field": "email",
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
              ]
            }} dataBinding={{"entity": "Loan", "endpoint": "/loan/", "row_key_fields": ["id"]}} />
        </div>
      </section>
    </main>    </div>
  );
};

export default Dashboard;
