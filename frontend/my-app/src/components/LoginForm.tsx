import { useState } from "react";
import { login } from "../api/authApi";
import { supabase } from "../api/supabaseClient";

export default function LoginForm() {
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleLogin = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = e.currentTarget;
    const formData = new FormData(form);
    const email = String(formData.get("email") ?? "").trim();
    const password = String(formData.get("password") ?? "");

    setIsSubmitting(true);
    setMessage("");
    try {
      const result = await login(email, password);
      if (!result.access_token || !result.refresh_token) {
        throw new Error("The authentication server did not return a session.");
      }

      const { error } = await supabase.auth.setSession({
        access_token: result.access_token,
        refresh_token: result.refresh_token,
      });
      if (error) {
        throw new Error(error.message);
      }
      setMessage("You are signed in.");
      form.reset();
    } catch (error) {
      setMessage(
        error instanceof Error ? `Error: ${error.message}` : "Login failed.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }
  return (
    <form onSubmit={handleLogin}>
      <h2>Log in</h2>
      <div>
        <label htmlFor="login-email">Email</label>
        <input
          id="login-email"
          name="email"
          type="email"
          autoComplete="email"
          required
        />
      </div>
      <div>
        <label htmlFor="login-password">Password</label>
        <input
          id="login-password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
        />
      </div>
      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Signing in..." : "Log in"}
      </button>
      {message && <p>{message}</p>}
    </form>
  );
}
