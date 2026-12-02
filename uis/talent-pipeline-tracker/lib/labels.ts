import type { CandidateStage, CandidateStatus } from "@/types";

interface Option<T extends string> {
  value: T;
  label: string;
  style: string;
}

export const STATUS_OPTIONS: Option<CandidateStatus>[] = [
  { value: "received", label: "Recibida", style: "bg-sky-100 text-sky-800" },
  { value: "in_progress", label: "En proceso", style: "bg-amber-100 text-amber-800" },
  { value: "selected", label: "Seleccionada", style: "bg-emerald-100 text-emerald-800" },
  { value: "discarded", label: "Descartada", style: "bg-stone-200 text-stone-700" },
];

export const STAGE_OPTIONS: Option<CandidateStage>[] = [
  { value: "pending", label: "Pendiente", style: "bg-stone-100 text-stone-700" },
  { value: "review", label: "Revisión de CV", style: "bg-orange-100 text-orange-800" },
  { value: "personal_interview", label: "Entrevista personal", style: "bg-violet-100 text-violet-800" },
  { value: "technical_interview", label: "Entrevista técnica", style: "bg-indigo-100 text-indigo-800" },
  { value: "offer_presented", label: "Oferta presentada", style: "bg-emerald-100 text-emerald-800" },
];

export const POSITION_SUGGESTIONS = [
  "Jefe/a de cocina",
  "Cocinero/a de línea",
  "Mesero/a",
  "Cajero/a",
  "Administrador/a de local",
  "Supervisor/a de operaciones",
  "Auxiliar de dirección",
];

export const labelFor = <T extends string>(options: Option<T>[], value: string) =>
  options.find((o) => o.value === value)?.label ?? value;

export const styleFor = <T extends string>(options: Option<T>[], value: string) =>
  options.find((o) => o.value === value)?.style ?? "bg-stone-100 text-stone-700";
