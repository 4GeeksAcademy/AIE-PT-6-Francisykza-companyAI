"use client";

import { useState } from "react";
import Feedback from "@/components/Feedback";
import FormField from "@/components/FormField";
import { POSITION_SUGGESTIONS } from "@/lib/labels";
import { toInput, validate } from "@/lib/validation";
import type { CandidateInput, FeedbackState, FormErrors, FormValues } from "@/types";

interface Props {
  initial: FormValues;
  submitLabel: string;
  feedback: FeedbackState | null;
  saving: boolean;
  onSubmit: (input: CandidateInput) => void;
}

export default function CandidateForm({ initial, submitLabel, feedback, saving, onSubmit }: Props) {
  const [values, setValues] = useState<FormValues>(initial);
  const [errors, setErrors] = useState<FormErrors>({});

  const change = (name: string, value: string) => {
    setValues((v) => ({ ...v, [name]: value }));
    setErrors((e) => ({ ...e, [name]: undefined }));
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const found = validate(values);
    setErrors(found);
    if (Object.keys(found).length === 0) onSubmit(toInput(values));
  };

  return (
    <form onSubmit={submit} noValidate className="space-y-4 rounded-xl border border-stone-200 bg-white p-5">
      <div className="grid gap-4 sm:grid-cols-2">
        <FormField label="Nombre completo" name="full_name" required value={values.full_name} error={errors.full_name} onChange={change} />
        <FormField label="Correo electrónico" name="email" type="email" required value={values.email} error={errors.email} onChange={change} />
        <FormField label="Teléfono" name="phone" type="tel" required value={values.phone} error={errors.phone} onChange={change} placeholder="+57 300 000 0000" />
        <FormField label="Puesto" name="position" required list="positions" value={values.position} error={errors.position} onChange={change} />
        <FormField label="Años de experiencia" name="experience_years" type="number" required value={values.experience_years} error={errors.experience_years} onChange={change} />
        <FormField label="LinkedIn (opcional)" name="linkedin_url" value={values.linkedin_url} error={errors.linkedin_url} onChange={change} placeholder="https://linkedin.com/in/…" />
        <FormField label="Enlace al CV (opcional)" name="cv_url" value={values.cv_url} error={errors.cv_url} onChange={change} placeholder="https://…" />
      </div>
      <datalist id="positions">
        {POSITION_SUGGESTIONS.map((p) => (
          <option key={p} value={p} />
        ))}
      </datalist>
      <Feedback feedback={feedback} />
      <button
        disabled={saving}
        className="rounded-lg bg-orange-700 px-5 py-2 text-sm font-semibold text-white hover:bg-orange-800 disabled:opacity-60"
      >
        {saving ? "Guardando…" : submitLabel}
      </button>
    </form>
  );
}
