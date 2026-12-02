interface Props {
  page: number;
  total: number;
  limit: number;
  onPage: (page: number) => void;
}

export default function Pagination({ page, total, limit, onPage }: Props) {
  const pages = Math.max(1, Math.ceil(total / limit));
  if (pages <= 1) return null;
  const btn = "rounded-lg border border-stone-300 bg-white px-3 py-1.5 text-sm font-semibold disabled:opacity-40";
  return (
    <nav className="flex items-center justify-center gap-3" aria-label="Paginación">
      <button className={btn} disabled={page <= 1} onClick={() => onPage(page - 1)}>← Anterior</button>
      <span className="text-sm text-stone-600">Página {page} de {pages}</span>
      <button className={btn} disabled={page >= pages} onClick={() => onPage(page + 1)}>Siguiente →</button>
    </nav>
  );
}
