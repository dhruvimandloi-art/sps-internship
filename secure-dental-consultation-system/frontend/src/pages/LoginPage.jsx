import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [email, setEmail] = useState("admin@dental.local");
  const [password, setPassword] = useState("Admin@123");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err?.response?.data?.error || "Login failed");
    }
  };

  return (
    <div className="min-h-screen grid place-items-center p-4">
      <form onSubmit={submit} className="card w-full max-w-md space-y-4">
        <h1 className="font-heading text-2xl">Secure Dental Login</h1>
        <input className="input" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
        <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
        {error && <p className="text-red-500 text-sm">{error}</p>}
        <button className="btn-primary w-full">Login</button>
        <div className="flex justify-between text-sm">
          <Link to="/register" className="text-clinic-700 dark:text-clinic-300">Create account</Link>
          <Link to="/forgot-password" className="text-clinic-700 dark:text-clinic-300">Forgot password?</Link>
        </div>
      </form>
    </div>
  );
}
