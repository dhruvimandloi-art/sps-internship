import { useEffect, useState } from "react";
import api from "../api/client";

const blank = {
  patient_id: "",
  symptoms: "",
  diagnosis: "",
  treatment_plan: "",
  notes: "",
  follow_up_date: "",
};

export default function ConsultationsPage() {
  const [form, setForm] = useState(blank);
  const [rows, setRows] = useState([]);

  const load = async () => {
    const { data: patients } = await api.get("/patients/");
    if (patients[0]) {
      const { data } = await api.get(`/consultations/patient/${patients[0].id}`);
      setRows(data);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    await api.post("/consultations/", form);
    setForm(blank);
    load();
  };

  return (
    <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <form className="card space-y-2" onSubmit={submit}>
        <h3 className="font-heading text-lg">New Consultation</h3>
        {Object.keys(blank).map((k) => (
          <input
            key={k}
            className="input"
            placeholder={k}
            value={form[k]}
            onChange={(e) => setForm({ ...form, [k]: e.target.value })}
          />
        ))}
        <button className="btn-primary w-full">Create Consultation</button>
      </form>

      <div className="card">
        <h3 className="font-heading text-lg mb-3">Consultation History</h3>
        <div className="space-y-2 text-sm max-h-[500px] overflow-y-auto">
          {rows.map((r) => (
            <article key={r.id} className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
              <p><strong>Diagnosis:</strong> {r.diagnosis}</p>
              <p><strong>Symptoms:</strong> {r.symptoms}</p>
              <p><strong>Treatment:</strong> {r.treatment_plan}</p>
              <p><strong>Follow-up:</strong> {r.follow_up_date || "N/A"}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
