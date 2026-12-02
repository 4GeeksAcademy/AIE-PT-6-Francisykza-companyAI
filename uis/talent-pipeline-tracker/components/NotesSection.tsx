"use client";

import { useState } from "react";
import ErrorState from "@/components/ErrorState";
import Feedback from "@/components/Feedback";
import LoadingState from "@/components/LoadingState";
import { useFetch } from "@/hooks/useFetch";
import { errorMessage } from "@/lib/api";
import { formatDateTime } from "@/lib/format";
import { addNote, deleteNote, getNotes } from "@/services/records";
import type { FeedbackState } from "@/types";

export default function NotesSection({ candidateId }: { candidateId: string }) {
  const { data: notes, error, loading, reload, setData } = useFetch(`notes:${candidateId}`, () =>
    getNotes(candidateId),
  );
  const [content, setContent] = useState("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const text = content.trim();
    if (!text) {
      setFeedback({ type: "error", message: "Escribe el contenido de la nota." });
      return;
    }
    setBusy(true);
    setFeedback(null);
    try {
      const note = await addNote(candidateId, text);
      setData([note, ...(notes ?? [])]);
      setContent("");
      setFeedback({ type: "success", message: "Nota añadida." });
    } catch (err) {
      setFeedback({ type: "error", message: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  const remove = async (noteId: string) => {
    setBusy(true);
    setFeedback(null);
    try {
      await deleteNote(candidateId, noteId);
      setData((notes ?? []).filter((n) => n.id !== noteId));
      setFeedback({ type: "success", message: "Nota eliminada." });
    } catch (err) {
      setFeedback({ type: "error", message: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="space-y-4 rounded-xl border border-stone-200 bg-white p-5">
      <h2 className="font-bold">Notas de entrevista</h2>

      <form onSubmit={submit} className="space-y-2">
        <label className="flex flex-col gap-1 text-xs font-semibold text-stone-600">
          Nueva nota
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={3}
            className="rounded-lg border border-stone-300 px-3 py-2 text-sm font-normal"
            placeholder="Impresiones de la entrevista, disponibilidad, expectativas…"
          />
        </label>
        <button
          disabled={busy}
          className="rounded-lg bg-orange-700 px-4 py-2 text-sm font-semibold text-white hover:bg-orange-800 disabled:opacity-60"
        >
          Añadir nota
        </button>
      </form>
      <Feedback feedback={feedback} />

      {loading && <LoadingState label="Cargando notas…" />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {!loading && !error && notes && (
        notes.length === 0 ? (
          <p className="text-sm text-stone-500">Todavía no hay notas.</p>
        ) : (
          <ul className="space-y-3">
            {notes.map((n) => (
              <li key={n.id} className="rounded-lg bg-stone-50 p-3">
                <p className="whitespace-pre-wrap text-sm">{n.content}</p>
                <div className="mt-2 flex items-center justify-between text-xs text-stone-500">
                  <span>{formatDateTime(n.created_at)}</span>
                  <button
                    onClick={() => remove(n.id)}
                    disabled={busy}
                    className="font-semibold text-red-700 hover:underline disabled:opacity-60"
                  >
                    Eliminar
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )
      )}
    </section>
  );
}
