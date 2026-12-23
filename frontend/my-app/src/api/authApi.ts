const apiBaseUrl = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export interface AuthResult {
  access_token?: string;
  refresh_token?: string;
  user?: {
    id: string;
    email?: string;
  };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

async function postAuth(
  path: "signup" | "login",
  payload: Record<string, string>,
): Promise<AuthResult> {
  const response = await fetch(`${apiBaseUrl}/auth/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  let result: unknown;
  try {
    result = await response.json();
  } catch {
    throw new Error("The authentication server returned an invalid response.");
  }

  if (!isRecord(result)) {
    throw new Error("The authentication server returned an invalid response.");
  }
  if (!response.ok) {
    const detail = result.detail;
    throw new Error(
      typeof detail === "string" ? detail : "Authentication request failed.",
    );
  }
  return result;
}

export function signup(
  name: string,
  email: string,
  password: string,
): Promise<AuthResult> {
  return postAuth("signup", { name, email, password });
}

export function login(email: string, password: string): Promise<AuthResult> {
  return postAuth("login", { email, password });
}
