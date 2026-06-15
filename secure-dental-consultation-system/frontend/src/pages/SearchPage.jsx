import { useState } from "react";
import api from "../api/client";

export default function SearchPage() {
  const [q, setQ] = useState("");
  const [results, setResults] = useState(null);

  const search = async (e) => {
    e.preventDefault();
    const { data } = await api.get(`/search/?q=${encodeURIComponent(q)}`);
    setResults(data);
  };

  return (
    <section className="card space-y-4">
      <h3 className="font-heading text-lg">Global Search</h3>
      <form onSubmit={search} className="flex flex-col md:flex-row gap-2">
        <input className="input" placeholder="Search by patient, diagnosis, medicine, OCR text" value={q} onChange={(e) => setQ(e.target.value)} />
        <button className="btn-primary">Search</button>
      </form>

      {results && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-sm">
          <div className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
            <h4 className="font-semibold mb-2">Patients ({results.patients.length})</h4>
            {results.patients.map((p) => <p key={p.id}>{p.name} - {p.patient_id}</p>)}
          </div>
          <div className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
            <h4 className="font-semibold mb-2">Consultations ({results.consultations.length})</h4>
            {results.consultations.map((c) => <p key={c.id}>{c.diagnosis}</p>)}
          </div>
          <div className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
            <h4 className="font-semibold mb-2">Prescriptions ({results.prescriptions.length})</h4>
            {results.prescriptions.map((p) => <p key={p.id}>#{p.id} {p.instructions}</p>)}
          </div>
          <div className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
            <h4 className="font-semibold mb-2">OCR Records ({results.ocr_records.length})</h4>
            {results.ocr_records.map((o) => <p key={o.id}>{o.extracted_text.slice(0, 120)}...</p>)}
          </div>
        </div>
      )}
    </section>
  );
}
