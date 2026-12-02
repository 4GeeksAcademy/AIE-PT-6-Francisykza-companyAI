"use client";

import Link from "next/link";
import CandidateRow from "@/components/CandidateRow";
import ErrorState from "@/components/ErrorState";
import FilterBar from "@/components/FilterBar";
import LoadingState from "@/components/LoadingState";
import Pagination from "@/components/Pagination";
import { useCandidateFilters } from "@/hooks/useCandidateFilters";
import { useFetch } from "@/hooks/useFetch";
import { PAGE_SIZE, getCandidates } from "@/services/records";

export default function CandidateListView() {
  const { filters, update, clear, query } = useCandidateFilters();
  const { data, error, loading, reload } = useFetch(`list:${query}`, () => getCandidates(filters));

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold">Candidaturas</h1>
        <p className="text-sm text-stone-500">
          {data ? `${data.total} resultado${data.total === 1 ? "" : "s"}` : "Equipo de Personas y Cultura"}
        </p>
      </div>

      <FilterBar filters={filters} onChange={update} onClear={clear} />

      {loading && <LoadingState label="Cargando candidaturas…" />}
      {error && <ErrorState message={error} onRetry={reload} />}

      {!loading && !error && data && (
        data.data.length === 0 ? (
          <div className="rounded-xl border border-dashed border-stone-300 p-10 text-center text-stone-500">
            <p>No hay candidaturas con estos filtros.</p>
            <Link href="/candidates/new" className="mt-2 inline-block font-semibold text-orange-700">
              Registrar una nueva
            </Link>
          </div>
        ) : (
          <>
            <ul className="space-y-3">
              {data.data.map((c) => (
                <CandidateRow key={c.id} candidate={c} from={query} />
              ))}
            </ul>
            <Pagination page={filters.page} total={data.total} limit={data.limit || PAGE_SIZE} onPage={(page) => update({ page })} />
          </>
        )
      )}
    </div>
  );
}
