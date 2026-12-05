import apiClient from "./client";

export interface LoginRequest {
  username: string;
  password: string;
}

export interface User {
  id: string;
  username: string;
  email: string;
  full_name: string;
  is_active: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export const authApi = {
  async login(data: LoginRequest) {
    const formData = new URLSearchParams();

    formData.append("username", data.username);
    formData.append("password", data.password);

    const response = await apiClient.post<TokenResponse>(
      "/auth/login",
      formData,
      {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      }
    );

    localStorage.setItem(
      "access_token",
      response.data.access_token
    );

    return response.data;
  },

  async getCurrentUser() {
    const response = await apiClient.get<User>("/auth/me");
    return response.data;
  },

  logout() {
    localStorage.removeItem("access_token");
  },
};