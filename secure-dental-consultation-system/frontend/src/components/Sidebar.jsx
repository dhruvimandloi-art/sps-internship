import { NavLink } from "react-router-dom";

const links = [
  ["Dashboard", "/"],
  ["Patients", "/patients"],
  ["Consultations", "/consultations"],
  ["Prescriptions", "/prescriptions"],
  ["OCR Module", "/ocr"],
  ["Search", "/search"],
];

export default function Sidebar() {
  return (
    <aside className="w-full md:w-64 card md:min-h-[calc(100vh-2rem)] animate-rise">
      <h1 className="font-heading text-xl font-bold text-clinic-700 dark:text-clinic-300">Secure Dental</h1>
      <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Consultation & Prescription Management</p>
      <nav className="mt-6 space-y-2">
        {links.map(([label, path]) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) =>
              `block px-3 py-2 rounded-lg text-sm transition ${
                isActive
                  ? "bg-clinic-600 text-white"
                  : "text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-800"
              }`
            }
          >
            {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
