import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { api, getStoredToken, storeToken } from "./api.js";

const AuthContext = createContext(null);

/**
 * @param {{ identifier: string; password: string }} credentials
 *   Use an email address or username (e.g. `sysadmin`). If the identifier
 *   contains `@`, it is sent as email; otherwise as `user_id`.
 */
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

  const login = useCallback(async (credentials) => {
    const raw = credentials.identifier?.trim() ?? "";
    if (!raw) {
      throw new Error("Email or username is required.");
    }
    const body = raw.includes("@")
      ? { email: raw.toLowerCase(), password: credentials.password }
      : { user_id: raw, password: credentials.password };
    const result = await api.login(body);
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

  const registerAndSignIn = useCallback(async (username, email, password) => {
    const result = await api.register(username.trim(), email.trim(), password);
    storeToken(result.access_token);
    setToken(result.access_token);
    try {
      const me = await api.me(result.access_token);
      setUser(me);
    } catch {
      setUser({
        id: result.user_id,
        email: email.trim(),
        is_sysadmin: false,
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

  const refreshUser = useCallback(async () => {
    if (!token) return null;
    const me = await api.me(token);
    setUser(me);
    return me;
  }, [token]);

  const updateProfile = useCallback(
    async ({ displayName, age, sex, phone, city }) => {
      if (!token) {
        throw new Error("Not signed in.");
      }
      const me = await api.updateProfile(token, {
        displayName,
        age,
        sex,
        phone,
        city,
      });
      setUser(me);
      return me;
    },
    [token],
  );

  const value = useMemo(
    () => ({
      token,
      user,
      status,
      login,
      registerAndSignIn,
      logout,
      refreshUser,
      updateProfile,
    }),
    [
      token,
      user,
      status,
      login,
      registerAndSignIn,
      logout,
      refreshUser,
      updateProfile,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
