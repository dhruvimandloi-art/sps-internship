export default function StatsCard({ title, value }) {
  return (
    <article className="card animate-rise">
      <p className="text-sm uppercase tracking-wide text-slate-500 dark:text-slate-400">{title}</p>
      <h3 className="mt-2 font-heading text-3xl font-bold text-clinic-700 dark:text-clinic-300">{value}</h3>
    </article>
  );
}
