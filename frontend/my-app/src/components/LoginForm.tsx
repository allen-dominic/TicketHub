
interface LoginFormValues {
  name: string;
  password: string;
}

export default function LoginForm() {
  return (
    <form action="/api/login" method="POST">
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
      <button type="submit">Log in</button>
    </form>
  );
}
