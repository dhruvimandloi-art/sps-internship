import { useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/client";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setMsg("");
    try {
      const { data } = await api.post("/auth/forgot-password", { email });
      setMsg(`${data.message} Token: ${data.reset_token || "Check mail integration"}`);
    } catch (err) {
      setError(err?.response?.data?.error || "Request failed");
    }
  };

  return (
    <div className="min-h-screen grid place-items-center p-4">
      <form onSubmit={submit} className="card w-full max-w-md space-y-4">
        <h1 className="font-heading text-2xl">Forgot Password</h1>
        <input className="input" placeholder="Email" onChange={(e) => setEmail(e.target.value)} />
        {error && <p className="text-red-500 text-sm">{error}</p>}
        {msg && <p className="text-green-600 text-sm">{msg}</p>}
        <button className="btn-primary w-full">Generate Reset Token</button>
        <Link to="/login" className="text-clinic-700 dark:text-clinic-300 text-sm">Back to login</Link>
      </form>
    </div>
  );
}
