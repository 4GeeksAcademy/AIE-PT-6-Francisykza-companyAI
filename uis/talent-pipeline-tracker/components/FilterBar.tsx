"use client";

import { useEffect, useState } from "react";
import { STAGE_OPTIONS, STATUS_OPTIONS } from "@/lib/labels";
import type { ListFilters } from "@/types";

interface Props {
  filters: ListFilters;
  onChange: (changes: Partial<ListFilters>) => void;
  onClear: () => void;
}

const selectClass = "rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm";

export default function FilterBar({ filters, onChange, onClear }: Props) {
  const [text, setText] = useState(filters.search);

  useEffect(() => {
    if (text === filters.search) return;
    const timer = setTimeout(() => onChange({ search: text.trim() }), 350);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [text]);

  const active = filters.status || filters.stage || filters.search;

  return (
    <div className="flex flex-wrap items-end gap-3 rounded-xl border border-stone-200 bg-white p-4">
      <label className="flex min-w-48 flex-1 flex-col gap-1 text-xs font-semibold text-stone-600">
        Buscar por nombre o correo
        <input
          type="search"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Ej. Marta, marta@correo.com"
          className="rounded-lg border border-stone-300 px-3 py-2 text-sm font-normal"
        />
      </label>
      <label className="flex flex-col gap-1 text-xs font-semibold text-stone-600">
        Estado
        <select value={filters.status} onChange={(e) => onChange({ status: e.target.value })} className={selectClass}>
          <option value="">Todos</option>
          {STATUS_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>{o.label}</option>
          ))}
        </select>
      </label>
      <label className="flex flex-col gap-1 text-xs font-semibold text-stone-600">
        Etapa
        <select value={filters.stage} onChange={(e) => onChange({ stage: e.target.value })} className={selectClass}>
          <option value="">Todas</option>
          {STAGE_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>{o.label}</option>
          ))}
        </select>
      </label>
      {active && (
        <button
          onClick={() => {
            setText("");
            onClear();
          }}
          className="rounded-lg px-3 py-2 text-sm font-semibold text-orange-700 hover:bg-orange-50"
        >
          Limpiar filtros
        </button>
      )}
    </div>
  );
}
