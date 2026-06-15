import { useEffect, useState } from "react";
import api from "../api/client";

export default function PrescriptionsPage() {
  const [patientId, setPatientId] = useState("");
  const [medicine, setMedicine] = useState("");
  const [instructions, setInstructions] = useState("");
  const [rows, setRows] = useState([]);

  const load = async () => {
    const { data } = await api.get("/prescriptions/");
    setRows(data);
  };

  useEffect(() => {
    load();
  }, []);

  const submitDigital = async (e) => {
    e.preventDefault();
    await api.post("/prescriptions/", {
      patient_id: Number(patientId),
      medicines: [{ name: medicine, dosage: "1-0-1", duration: "5 days" }],
      instructions,
    });
    setMedicine("");
    setInstructions("");
    load();
  };

  const uploadHandwritten = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const form = new FormData();
    form.append("patient_id", patientId);
    form.append("file", file);
    await api.post("/prescriptions/upload", form);
    load();
  };

  return (
    <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <form className="card space-y-2" onSubmit={submitDigital}>
        <h3 className="font-heading text-lg">Create Digital Prescription</h3>
        <input className="input" placeholder="Patient ID" value={patientId} onChange={(e) => setPatientId(e.target.value)} />
        <input className="input" placeholder="Medicine Name" value={medicine} onChange={(e) => setMedicine(e.target.value)} />
        <textarea className="input" placeholder="Instructions" value={instructions} onChange={(e) => setInstructions(e.target.value)} />
        <button className="btn-primary w-full">Save Prescription</button>
        <label className="btn-secondary w-full text-center cursor-pointer block">
          Upload Handwritten Prescription
          <input type="file" className="hidden" onChange={uploadHandwritten} />
        </label>
      </form>

      <div className="card">
        <h3 className="font-heading text-lg mb-3">Prescription History</h3>
        <div className="space-y-2 max-h-[500px] overflow-y-auto">
          {rows.map((row) => (
            <article key={row.id} className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800 text-sm">
              <p><strong>ID:</strong> {row.id}</p>
              <p><strong>Patient:</strong> {row.patient_id}</p>
              <p><strong>Medicines:</strong> {JSON.stringify(row.medicines)}</p>
              <p><strong>Instructions:</strong> {row.instructions}</p>
              {row.pdf_path && (
                <a className="text-clinic-700 dark:text-clinic-300" href={`${import.meta.env.VITE_API_URL || "http://localhost:5000/api"}/prescriptions/${row.id}/pdf`} target="_blank" rel="noreferrer">
                  Download PDF
                </a>
              )}
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
