// 鉴权：状态、当前用户、登录/初始化/登出
import { api } from "./api";

export type AuthStatus = { disabled: boolean; needs_setup: boolean };
export type User = { email: string };

export const getAuthStatus = () => api<AuthStatus>("/api/auth/status");
export const getMe = () => api<{ user: User }>("/api/auth/me");
export const login = (email: string, password: string) =>
  api("/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
export const setup = (email: string, password: string) =>
  api("/api/auth/setup", { method: "POST", body: JSON.stringify({ email, password }) });
export const logout = () => api("/api/auth/logout", { method: "POST" });
