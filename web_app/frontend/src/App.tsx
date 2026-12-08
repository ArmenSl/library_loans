import React from "react";
import { Routes, Route, Navigate, NavLink } from "react-router-dom";
import { TableProvider } from "./contexts/TableContext";
import { LibrarianSessionProvider, LibrarianPicker, useLibrarian } from "./components/LibrarianSession";
import Dashboard from "./pages/Dashboard";
import Books from "./pages/Books";
import Members from "./pages/Members";
import Loans from "./pages/Loans";
import Reservations from "./pages/Reservations";
import Librarians from "./pages/Librarians";

/** The screens of the app, in the order the navigation shows them. */
const NAV_ITEMS = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/books", label: "Books" },
  { to: "/members", label: "Members" },
  { to: "/loans", label: "Loans" },
  { to: "/reservations", label: "Reservations" },
  { to: "/librarians", label: "Librarians" },
];

const TopNav: React.FC = () => {
  const { librarian } = useLibrarian();
  return (
    <nav className="ds-nav" aria-label="Main navigation">
      <div style={{ display: "flex", alignItems: "center", gap: "var(--ds-space-md)", flexWrap: "wrap" }}>
        <strong style={{ fontSize: "1.05rem", color: "var(--ds-text)" }}>Library Loans</strong>
        <div style={{ display: "flex", alignItems: "center", gap: "0.25rem", flexWrap: "wrap" }}>
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className="ds-btn"
              style={({ isActive }) => ({
                padding: "0.375rem 0.75rem",
                textDecoration: "none",
                borderColor: isActive ? "var(--ds-primary)" : "var(--ds-border)",
                backgroundColor: isActive ? "var(--ds-primary)" : "var(--ds-surface)",
                color: isActive ? "#ffffff" : "var(--ds-text)",
              })}
            >
              {item.label}
            </NavLink>
          ))}
        </div>
      </div>
      <div style={{ display: "flex", alignItems: "flex-end", gap: "var(--ds-space-md)" }}>
        <LibrarianPicker />
        {!librarian && (
          <span className="ds-badge" style={{ backgroundColor: "rgba(220, 38, 38, 0.12)", color: "#b91c1c" }}>
            Read only
          </span>
        )}
      </div>
    </nav>
  );
};

function App() {
  return (
    <LibrarianSessionProvider>
      <TableProvider>
        <div className="app-container">
          <TopNav />
          <main className="app-main">
            <Routes>
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/books" element={<Books />} />
              <Route path="/members" element={<Members />} />
              <Route path="/loans" element={<Loans />} />
              <Route path="/reservations" element={<Reservations />} />
              <Route path="/librarians" element={<Librarians />} />
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </main>
          <footer style={{ padding: "12px 16px", textAlign: "center", fontSize: "12px", opacity: 0.7 }}>
            <a href="https://github.com/BESSER-PEARL/BESSER" target="_blank" rel="noopener noreferrer" style={{ color: "inherit" }}>
              Built with BESSER
            </a>
          </footer>
        </div>
      </TableProvider>
    </LibrarianSessionProvider>
  );
}
export default App;
