import { useEffect, useState } from "react";
import api from "../api/client";
import StatsCard from "../components/StatsCard";

export default function DashboardPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/dashboard/").then((res) => setData(res.data));
  }, []);

  if (!data) return <div className="card">Loading dashboard...</div>;

  return (
    <section className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatsCard title="Total Patients" value={data.total_patients} />
        <StatsCard title="Consultations" value={data.total_consultations} />
        <StatsCard title="Prescriptions" value={data.total_prescriptions} />
        <StatsCard title="OCR Documents" value={data.total_ocr_documents} />
      </div>
      <div className="card">
        <h3 className="font-heading text-lg mb-3">Recent Activities</h3>
        <div className="space-y-2 text-sm">
          {data.recent_activities.map((item, idx) => (
            <div key={`${item.created_at}-${idx}`} className="p-2 rounded bg-slate-100 dark:bg-slate-800">
              <strong>{item.action}</strong> on {item.resource_type} #{item.resource_id || "-"}
              <span className="block text-xs text-slate-500">{new Date(item.created_at).toLocaleString()}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
