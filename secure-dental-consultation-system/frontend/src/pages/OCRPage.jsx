import { useEffect, useState } from "react";
import api from "../api/client";

export default function OCRPage() {
  const [patientId, setPatientId] = useState("");
  const [sourceType, setSourceType] = useState("prescription");
  const [records, setRecords] = useState([]);

  const load = async () => {
    const { data } = await api.get("/ocr/");
    setRecords(data);
  };

  useEffect(() => {
    load();
  }, []);

  const upload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("patient_id", patientId);
    formData.append("source_type", sourceType);

    await api.post("/ocr/upload", formData);
    load();
  };

  return (
    <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <div className="card space-y-3">
        <h3 className="font-heading text-lg">AI OCR Module</h3>
        <input className="input" placeholder="Patient ID (optional)" value={patientId} onChange={(e) => setPatientId(e.target.value)} />
        <select className="input" value={sourceType} onChange={(e) => setSourceType(e.target.value)}>
          <option value="prescription">Prescription</option>
          <option value="medical_report">Medical Report</option>
          <option value="dental_report">Dental Report</option>
        </select>
        <label className="btn-primary w-full text-center cursor-pointer block">
          Upload Image for OCR
          <input className="hidden" type="file" accept="image/*" onChange={upload} />
        </label>
      </div>

      <div className="card max-h-[550px] overflow-y-auto">
        <h3 className="font-heading text-lg mb-3">Extracted OCR Text</h3>
        <div className="space-y-3 text-sm">
          {records.map((record) => (
            <article key={record.id} className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800">
              <p><strong>Type:</strong> {record.source_type}</p>
              <p><strong>Patient:</strong> {record.patient_id || "N/A"}</p>
              <pre className="whitespace-pre-wrap mt-2">{record.extracted_text}</pre>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
