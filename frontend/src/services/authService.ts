import { requestJson } from "./apiClient";
import type { LoginRequest, LoginResponse, RegisterRequest, User } from "../types/auth";

export const authService = {
  login(credentials: LoginRequest): Promise<LoginResponse> {
    const body = new URLSearchParams();
    body.set("username", credentials.email);
    body.set("password", credentials.password);

    return requestJson<LoginResponse>("/auth/login", {
      method: "POST",
      body,
    });
  },

  register(payload: RegisterRequest): Promise<User> {
    return requestJson<User>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getCurrentUser(token: string): Promise<User> {
    return requestJson<User>("/users/me", {
      method: "GET",
    }, token);
  },
};