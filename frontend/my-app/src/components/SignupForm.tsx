import { useState } from "react";
import { signup } from "../api/authApi";
import { supabase } from "../api/supabaseClient";

export default function SignupForm() {
  const [message, setMessage] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = e.currentTarget;
    const formData = new FormData(form);
    const name = String(formData.get("name") ?? "").trim();
    const email = String(formData.get("email") ?? "").trim();
    const password = String(formData.get("password") ?? "");

    setIsSubmitting(true);
    setMessage("");
    try {
      const result = await signup(name, email, password);
      if (result.access_token && result.refresh_token) {
        const { error } = await supabase.auth.setSession({
          access_token: result.access_token,
          refresh_token: result.refresh_token,
        });
        if (error) {
          throw new Error(error.message);
        }
        setMessage("Success! Account created and you are signed in.");
      } else {
        setMessage("Account created. Check your email to confirm your account.");
      }
      form.reset();
    } catch (error) {
      setMessage(
        error instanceof Error ? `Error: ${error.message}` : "Signup failed.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }
  return (
    <form onSubmit={handleSubmit}>
      <h2>Sign up</h2>
      <div>
        <label htmlFor="signup-name">Name</label>
        <input
          id="signup-name"
          name="name"
          type="text"
          autoComplete="name"
          required
        />
      </div>
      <div>
        <label htmlFor="signup-email">Email</label>
        <input
          id="signup-email"
          name="email"
          type="email"
          autoComplete="email"
          required
        />
      </div>
      <div>
        <label htmlFor="signup-password">Password</label>
        <input
          id="signup-password"
          name="password"
          type="password"
          autoComplete="new-password"
          minLength={6}
          required
        />
      </div>
      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Creating account..." : "Create account"}
      </button>
      {message && <p>{message}</p>}
    </form>
  );
}
