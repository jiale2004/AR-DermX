import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { api, getStoredToken, storeToken } from "./api.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => getStoredToken());
  const [user, setUser] = useState(null);
  const [status, setStatus] = useState("loading"); // 'loading' | 'authenticated' | 'anonymous'

  useEffect(() => {
    let cancelled = false;
    async function hydrate() {
      if (!token) {
        if (!cancelled) setStatus("anonymous");
        return;
      }
      try {
        const me = await api.me(token);
        if (cancelled) return;
        setUser(me);
        setStatus("authenticated");
      } catch {
        if (cancelled) return;
        storeToken(null);
        setToken(null);
        setUser(null);
        setStatus("anonymous");
      }
    }
    hydrate();
    return () => {
      cancelled = true;
    };
  }, [token]);

  const login = useCallback(async (userId, password) => {
    const result = await api.login(userId, password);
    storeToken(result.access_token);
    setToken(result.access_token);
    try {
      const me = await api.me(result.access_token);
      setUser(me);
    } catch {
      setUser({
        id: result.user_id,
        email: "",
        is_sysadmin: result.is_sysadmin,
      });
    }
    setStatus("authenticated");
    return result;
  }, []);

  const logout = useCallback(() => {
    storeToken(null);
    setToken(null);
    setUser(null);
    setStatus("anonymous");
  }, []);

  const value = useMemo(
    () => ({ token, user, status, login, logout }),
    [token, user, status, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
