import { useEffect, useState } from "react";
import api from "../api/client";

const initialState = {
  patient_id: "",
  name: "",
  age: "",
  gender: "Male",
  phone_number: "",
  email: "",
  address: "",
  medical_history: "",
  dental_history: "",
};

export default function PatientsPage() {
  const [patients, setPatients] = useState([]);
  const [form, setForm] = useState(initialState);

  const load = async () => {
    const { data } = await api.get("/patients/");
    setPatients(data);
  };

  useEffect(() => {
    load();
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    await api.post("/patients/", form);
    setForm(initialState);
    load();
  };

  const remove = async (id) => {
    await api.delete(`/patients/${id}`);
    load();
  };

  return (
    <section className="grid grid-cols-1 xl:grid-cols-3 gap-4">
      <form onSubmit={submit} className="card space-y-2 xl:col-span-1">
        <h3 className="font-heading text-lg">Add Patient</h3>
        {Object.keys(initialState).map((k) => (
          <input
            key={k}
            className="input"
            placeholder={k}
            value={form[k]}
            onChange={(e) => setForm({ ...form, [k]: e.target.value })}
          />
        ))}
        <button className="btn-primary w-full">Save Patient</button>
      </form>

      <div className="card xl:col-span-2 overflow-x-auto">
        <h3 className="font-heading text-lg mb-3">Patients</h3>
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left border-b border-slate-300 dark:border-slate-700">
              <th>Name</th>
              <th>Age</th>
              <th>Gender</th>
              <th>Phone</th>
              <th>Email</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {patients.map((p) => (
              <tr key={p.id} className="border-b border-slate-200 dark:border-slate-800">
                <td>{p.name}</td>
                <td>{p.age}</td>
                <td>{p.gender}</td>
                <td>{p.phone_number}</td>
                <td>{p.email}</td>
                <td>
                  <button className="btn-secondary" onClick={() => remove(p.id)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
