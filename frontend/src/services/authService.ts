import { requestJson } from "./apiClient";
import type { LoginRequest, LoginResponse, User } from "../types/auth";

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

  getCurrentUser(token: string): Promise<User> {
    return requestJson<User>("/users/me", {
      method: "GET",
    }, token);
  },
};