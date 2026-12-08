// Who is acting on the app.
//
// Books, members and loans are managed by librarians: the backend refuses
// those writes unless the request names the librarian it acts as. This module
// keeps that librarian, sends it with every write, and offers the picker that
// chooses it.
import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import axios from "axios";
import { librarianApi } from "../api/generated/client";
import type { Librarian } from "../api/generated/types";

/** The header the backend reads the acting librarian from. */
export const LIBRARIAN_HEADER = "X-Librarian-Id";

const STORAGE_KEY = "library-loans.acting-librarian";

const LibrarianContext = createContext<{
  librarian: Librarian | null;
  librarians: Librarian[];
  loading: boolean;
  error: string | null;
  signIn: (librarianId: number) => void;
  signOut: () => void;
}>({
  librarian: null,
  librarians: [],
  loading: false,
  error: null,
  signIn: () => {},
  signOut: () => {},
});

/** The librarian the app acts as, and the ways to change it. */
export const useLibrarian = () => useContext(LibrarianContext);

const readStoredId = (): number | null => {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = Number(raw);
    return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
  } catch {
    return null;
  }
};

export const LibrarianSessionProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [librarians, setLibrarians] = useState<Librarian[]>([]);
  const [librarian, setLibrarian] = useState<Librarian | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // The librarians who can act, and the one that was acting last time.
  useEffect(() => {
    let cancelled = false;
    librarianApi
      .list()
      .then((records) => {
        if (cancelled) return;
        const available = Array.isArray(records) ? records : [];
        setLibrarians(available);
        const storedId = readStoredId();
        const restored = available.find((item) => item.id === storedId);
        if (restored) {
          setLibrarian(restored);
          window.localStorage.setItem(STORAGE_KEY, String(restored.id));
        } else if (available.length > 0) {
          // Nobody has acted yet: start as the first librarian, so the app is
          // usable straight away. The picker still names who acts and lets
          // another librarian take over.
          setLibrarian(available[0]);
          window.localStorage.setItem(STORAGE_KEY, String(available[0].id));
        } else {
          setLibrarian(null);
        }
        setError(null);
      })
      .catch((err) => {
        if (cancelled) return;
        console.error("[LibrarianSession] Could not load the librarians:", err);
        setError("The list of librarians could not be loaded.");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // Every write names the acting librarian. Reads stay untouched.
  useEffect(() => {
    const requestInterceptor = axios.interceptors.request.use((config) => {
      const acting = window.localStorage.getItem(STORAGE_KEY);
      if (acting) {
        config.headers = config.headers ?? {};
        (config.headers as any)[LIBRARIAN_HEADER] = acting;
      }
      return config;
    });
    return () => axios.interceptors.request.eject(requestInterceptor);
  }, []);

  const signIn = useCallback(
    (librarianId: number) => {
      const chosen = librarians.find((item) => item.id === librarianId);
      if (!chosen) return;
      setLibrarian(chosen);
      window.localStorage.setItem(STORAGE_KEY, String(chosen.id));
      // The tables show what changed; a new acting librarian may see other rows.
      window.dispatchEvent(new CustomEvent("library-loans:session-changed"));
    },
    [librarians]
  );

  const signOut = useCallback(() => {
    setLibrarian(null);
    window.localStorage.removeItem(STORAGE_KEY);
    window.dispatchEvent(new CustomEvent("library-loans:session-changed"));
  }, []);

  const value = useMemo(
    () => ({ librarian, librarians, loading, error, signIn, signOut }),
    [librarian, librarians, loading, error, signIn, signOut]
  );

  return <LibrarianContext.Provider value={value}>{children}</LibrarianContext.Provider>;
};

/**
 * The picker in the navigation: the librarians who can act, and who acts now.
 */
export const LibrarianPicker: React.FC = () => {
  const { librarian, librarians, loading, error, signIn, signOut } = useLibrarian();

  if (loading) {
    return (
      <div className="ds-field" style={{ marginBottom: 0, minWidth: "220px" }}>
        <label className="ds-label" htmlFor="acting-librarian">
          Acting librarian
        </label>
        <input id="acting-librarian" className="ds-input" type="text" value="Loading…" readOnly />
      </div>
    );
  }

  if (error) {
    return (
      <div className="ds-notice" role="status">
        {error}
      </div>
    );
  }

  return (
    <div className="ds-field" style={{ marginBottom: 0, minWidth: "240px" }}>
      <label className="ds-label" htmlFor="acting-librarian">
        Acting librarian
      </label>
      <select
        id="acting-librarian"
        className="ds-input"
        value={librarian ? String(librarian.id) : ""}
        onChange={(event) => {
          const value = event.target.value;
          if (value === "") {
            signOut();
            return;
          }
          signIn(Number(value));
        }}
      >
        <option value="">Nobody signed in</option>
        {librarians.map((item) => (
          <option key={item.id} value={String(item.id)}>
            {item.name}
            {item.employeeId ? ` (${item.employeeId})` : ""}
          </option>
        ))}
      </select>
    </div>
  );
};
