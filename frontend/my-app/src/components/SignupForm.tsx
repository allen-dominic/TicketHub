import { useState } from "react";
import { supabase } from '../api/supabaseClient';

interface SignupFormValues {
  name: string;
  email: string;
  password: string;
}
/*
FIX: Uncaught (in promise) TypeError: Cannot read properties of null (reading 'reset')
    at handleSubmit (SignupForm.tsx:30:19)

*/
export default function SignupForm() {
  const [message, setMessage] = useState<string>('');

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const name = formData.get('name') as string;
    const email = formData.get('email') as string;
    const password = formData.get('password') as string;
    const userInfo = Object.fromEntries(formData.entries()) as unknown as SignupFormValues;
    
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
    });
    if (error) {
      setMessage(`Error: ${error.message}`);
    } else if (data.user) {
      setMessage('Success! Account created.');
    }

    e.currentTarget.reset();
    console.log({name, email, password}, userInfo);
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
          required
        />
      </div>
      <button type="submit">Create account</button>
    </form>
  );
}
