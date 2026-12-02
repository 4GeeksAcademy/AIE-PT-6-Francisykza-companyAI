"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import CandidateForm from "@/components/CandidateForm";
import ErrorState from "@/components/ErrorState";
import LoadingState from "@/components/LoadingState";
import { useFetch } from "@/hooks/useFetch";
import { errorMessage } from "@/lib/api";
import { emptyValues, toValues } from "@/lib/validation";
import { createCandidate, getCandidate, replaceCandidate } from "@/services/records";
import type { Candidate, CandidateInput, FeedbackState } from "@/types";

function FormShell({ title, backHref, children }: { title: string; backHref: string; children: React.ReactNode }) {
  return (
    <div className="space-y-5">
      <Link href={backHref} className="text-sm font-semibold text-orange-700 hover:underline">← Volver</Link>
      <h1 className="text-2xl font-bold">{title}</h1>
      {children}
    </div>
  );
}

function CreateForm() {
  const router = useRouter();
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const submit = async (input: CandidateInput) => {
    setSaving(true);
    setFeedback(null);
    try {
      const created = await createCandidate(input);
      setFeedback({ type: "success", message: "Candidatura registrada. Abriendo la ficha…" });
      router.push(`/candidates/${created.id}`);
    } catch (error) {
      setFeedback({ type: "error", message: errorMessage(error) });
      setSaving(false);
    }
  };

  return (
    <FormShell title="Nueva candidatura" backHref="/">
      <CandidateForm initial={emptyValues} submitLabel="Registrar candidatura" feedback={feedback} saving={saving} onSubmit={submit} />
    </FormShell>
  );
}

function EditForm({ candidate }: { candidate: Candidate }) {
  const router = useRouter();
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const submit = async (input: CandidateInput) => {
    setSaving(true);
    setFeedback(null);
    try {
      await replaceCandidate(candidate.id, input);
      setFeedback({ type: "success", message: "Cambios guardados. Volviendo a la ficha…" });
      router.push(`/candidates/${candidate.id}`);
    } catch (error) {
      setFeedback({ type: "error", message: errorMessage(error) });
      setSaving(false);
    }
  };

  return (
    <FormShell title={`Editar: ${candidate.full_name}`} backHref={`/candidates/${candidate.id}`}>
      <CandidateForm initial={toValues(candidate)} submitLabel="Guardar cambios" feedback={feedback} saving={saving} onSubmit={submit} />
    </FormShell>
  );
}

function EditLoader({ id }: { id: string }) {
  const { data, error, loading, reload } = useFetch(`candidate:${id}`, () => getCandidate(id));
  if (loading) return <LoadingState label="Cargando candidatura…" />;
  if (error || !data) return <ErrorState message={error ?? "No se pudo cargar."} onRetry={reload} />;
  return <EditForm candidate={data} />;
}

export default function CandidateFormView({ id }: { id?: string }) {
  return id ? <EditLoader id={id} /> : <CreateForm />;
}
