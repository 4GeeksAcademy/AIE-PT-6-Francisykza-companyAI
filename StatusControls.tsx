"use client";

import { useState } from "react";
import Feedback from "@/components/Feedback";
import { errorMessage } from "@/lib/api";
import { STAGE_OPTIONS, STATUS_OPTIONS } from "@/lib/labels";
import { patchCandidate } from "@/services/records";
import type { Candidate, CandidatePatch, FeedbackState } from "@/types";

interface Props {
  candidate: Candidate;
  onUpdated: (candidate: Candidate) => void;
}

export default function StatusControls({ candidate, onUpdated }: Props) {
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);

  const change = async (patch: CandidatePatch) => {
    setSaving(true);
    setFeedback(null);
    try {
      const updated = await patchCandidate(candidate.id, patch);
      onUpdated(updated);
      setFeedback({ type: "success", message: "Cambio guardado." });
    } catch (error) {
      setFeedback({ type: "error", message: errorMessage(error) });
    } finally {
      setSaving(false);
    }
  };

  const selectClass = "rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm disabled:opacity-60";

  return (
    <section className="space-y-3 rounded-xl border border-stone-200 bg-white p-5">
      <h2 className="font-bold">Seguimiento</h2>
      <div className="flex flex-wrap gap-4">
        <label className="flex flex-col gap-1 text-xs font-semibold text-stone-600">
          Estado
          <select
            value={candidate.status}
            disabled={saving}
            onChange={(e) => change({ status: e.target.value as Candidate["status"] })}
            className={selectClass}
          >
            {STATUS_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1 text-xs font-semibold text-stone-600">
          Etapa
          <select
            value={candidate.stage}
            disabled={saving}
            onChange={(e) => change({ stage: e.target.value as Candidate["stage"] })}
            className={selectClass}
          >
            {STAGE_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </label>
      </div>
      {saving && <p className="text-sm text-stone-500">Guardando…</p>}
      <Feedback feedback={feedback} />
    </section>
  );
}
