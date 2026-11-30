"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { useQueryClient } from "@tanstack/react-query";
import { api, ApiError, getAuthToken, setAuthToken, type UserOut } from "./api";

interface AuthContextValue {
  user: UserOut | null;
  tourLoginUserId: number | null;
  isLoading: boolean;
  signup: (email: string, fullName: string, password: string, organisation?: {company_name:string;industry:string;industry_domain:string}) => Promise<UserOut>;
  login: (email: string, password: string) => Promise<UserOut>;
  logout: () => Promise<void>;
  hasPermission: (perm: string) => boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserOut | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [tourLoginUserId, setTourLoginUserId] = useState<number | null>(null);
  const queryClient = useQueryClient();

  useEffect(() => {
    let active = true;
    const token = getAuthToken();
    if (!token) {
      setIsLoading(false);
      return;
    }
    // Ensure cookie is in sync with localStorage for server-side Next.js middleware
    document.cookie = `rsf_session=${encodeURIComponent(token)}; path=/; max-age=604800; SameSite=Lax`;
    api
      .me()
      .then((u) => { if (active) setUser(u); })
      .catch((error: unknown) => {
        if (!active) return;
        if (error instanceof ApiError && [401, 403].includes(error.status) && getAuthToken() === token) {
          setAuthToken(null);
        }
        setUser(null);
      })
      .finally(() => { if (active) setIsLoading(false); });
    return () => { active = false; };
  }, []);

  const signup = useCallback(
    async (email: string, fullName: string, password: string, organisation?: {company_name:string;industry:string;industry_domain:string}) => {
      const res = await api.signup({ email, full_name: fullName, password, ...organisation });
      setAuthToken(res.access_token);
      setUser(res.user);
      await queryClient.invalidateQueries();
      return res.user;
    },
    [queryClient]
  );

  const login = useCallback(
    async (email: string, password: string) => {
      const res = await api.login({ email, password });
      setTourLoginUserId(res.user.id);
      setAuthToken(res.access_token);
      setUser(res.user);
      await queryClient.invalidateQueries();
      return res.user;
    },
    [queryClient]
  );

  const logout = useCallback(async () => {
    try {
      if (getAuthToken()) {
        await api.logout();
      }
    } catch {
      // ignore stateless logout errors
    }
    setAuthToken(null);
    setUser(null);
    setTourLoginUserId(null);
    try {
      localStorage.removeItem("rsf_fresher_journey");
    } catch {
      // ignore
    }
    queryClient.clear();
  }, [queryClient]);

  const hasPermission = useCallback(
    (perm: string) => Boolean(user?.permissions?.includes(perm)),
    [user]
  );

  return (
    <AuthContext.Provider value={{ user, tourLoginUserId, isLoading, signup, login, logout, hasPermission }}>
      {children}
    </AuthContext.Provider>
  );
}

export function isSafeAuthRedirect(path: string | null): path is string {
  return Boolean(
    path &&
      path.startsWith("/") &&
      !path.startsWith("//") &&
      !path.startsWith("/login") &&
      !path.startsWith("/signup")
  );
}

export function buildAuthRedirectUrl(
  authPath: "/login" | "/signup",
  targetPath: string,
  roleLabel?: string | null
): string {
  const params = new URLSearchParams({ from: targetPath });
  if (roleLabel) {
    params.set("role", roleLabel);
  }
  return `${authPath}?${params.toString()}`;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
