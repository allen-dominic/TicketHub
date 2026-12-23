export default function SignupForm() {
  return (
    <form action="/api/signup" method="POST">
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
          required
        />
      </div>
      <button type="submit">Create account</button>
    </form>
  );
}
