import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function RegisterPage() {
  const navigate = useNavigate();
  const { register } = useAuth();
  const [form, setForm] = useState({ full_name: "", email: "", password: "", role: "receptionist" });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await register(form);
      setMessage("Registration successful. Please login.");
      setTimeout(() => navigate("/login"), 800);
    } catch (err) {
      setError(err?.response?.data?.error || "Registration failed");
    }
  };

  return (
    <div className="min-h-screen grid place-items-center p-4">
      <form onSubmit={submit} className="card w-full max-w-md space-y-4">
        <h1 className="font-heading text-2xl">Register User</h1>
        <input className="input" placeholder="Full name" onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
        <input className="input" placeholder="Email" onChange={(e) => setForm({ ...form, email: e.target.value })} />
        <input className="input" type="password" placeholder="Password" onChange={(e) => setForm({ ...form, password: e.target.value })} />
        <select className="input" onChange={(e) => setForm({ ...form, role: e.target.value })} value={form.role}>
          <option value="receptionist">Receptionist</option>
          <option value="dentist">Dentist</option>
          <option value="admin">Admin</option>
        </select>
        {error && <p className="text-red-500 text-sm">{error}</p>}
        {message && <p className="text-green-600 text-sm">{message}</p>}
        <button className="btn-primary w-full">Register</button>
        <Link to="/login" className="text-clinic-700 dark:text-clinic-300 text-sm">Back to login</Link>
      </form>
    </div>
  );
}
