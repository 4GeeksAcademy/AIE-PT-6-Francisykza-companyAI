"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { StageBadge, StatusBadge } from "@/components/Badge";
import ErrorState from "@/components/ErrorState";
import LoadingState from "@/components/LoadingState";
import NotesSection from "@/components/NotesSection";
import StatusControls from "@/components/StatusControls";
import { useFetch } from "@/hooks/useFetch";
import { formatDate } from "@/lib/format";
import { getCandidate } from "@/services/records";

const Field = ({ label, children }: { label: string; children: React.ReactNode }) => (
  <div>
    <dt className="text-xs font-semibold uppercase text-stone-500">{label}</dt>
    <dd className="mt-0.5 break-words text-sm">{children}</dd>
  </div>
);

const ExternalLink = ({ url, text }: { url: string | null; text: string }) =>
  url ? (
    <a href={url} target="_blank" rel="noopener noreferrer" className="font-semibold text-orange-700 hover:underline">
      {text}
    </a>
  ) : (
    <span className="text-stone-400">No indicado</span>
  );

export default function CandidateDetailView({ id }: { id: string }) {
  const from = useSearchParams().get("from") ?? "";
  const { data: candidate, error, loading, reload, setData } = useFetch(`candidate:${id}`, () => getCandidate(id));

  const backHref = from ? `/?${from}` : "/";

  return (
    <div className="space-y-5">
      <Link href={backHref} className="text-sm font-semibold text-orange-700 hover:underline">
        ← Volver al listado
      </Link>

      {loading && <LoadingState label="Cargando candidatura…" />}
      {error && <ErrorState message={error} onRetry={reload} />}

      {!loading && !error && candidate && (
        <>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h1 className="text-2xl font-bold">{candidate.full_name}</h1>
              <p className="text-stone-500">{candidate.position}</p>
              <div className="mt-2 flex flex-wrap gap-2">
                <StatusBadge value={candidate.status} />
                <StageBadge value={candidate.stage} />
              </div>
            </div>
            <Link
              href={`/candidates/${candidate.id}/edit`}
              className="rounded-lg border border-stone-300 bg-white px-4 py-2 text-sm font-semibold hover:bg-stone-50"
            >
              Editar datos
            </Link>
          </div>

          <section className="rounded-xl border border-stone-200 bg-white p-5">
            <dl className="grid gap-4 sm:grid-cols-2">
              <Field label="Correo">{candidate.email}</Field>
              <Field label="Teléfono">{candidate.phone}</Field>
              <Field label="Años de experiencia">{candidate.experience_years}</Field>
              <Field label="Fecha de solicitud">{formatDate(candidate.applied_at)}</Field>
              <Field label="LinkedIn"><ExternalLink url={candidate.linkedin_url} text="Ver perfil" /></Field>
              <Field label="Currículum"><ExternalLink url={candidate.cv_url} text="Abrir CV" /></Field>
            </dl>
          </section>

          <StatusControls candidate={candidate} onUpdated={setData} />
          <NotesSection candidateId={candidate.id} />
        </>
      )}
    </div>
  );
}
