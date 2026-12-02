import type { Candidate, CandidateInput, FormErrors, FormValues } from "@/types";

export const emptyValues: FormValues = {
  full_name: "",
  email: "",
  phone: "",
  position: "",
  linkedin_url: "",
  cv_url: "",
  experience_years: "",
};

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PHONE = /^[+()\d\s.-]{7,}$/;

const isUrl = (value: string) => {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:";
  } catch {
    return false;
  }
};

export const validate = (values: FormValues): FormErrors => {
  const errors: FormErrors = {};
  const years = Number(values.experience_years);

  if (!values.full_name.trim()) errors.full_name = "Escribe el nombre completo.";
  if (!values.email.trim()) errors.email = "Escribe el correo electrónico.";
  else if (!EMAIL.test(values.email.trim())) errors.email = "El correo no es válido.";
  if (!values.phone.trim()) errors.phone = "Escribe el teléfono.";
  else if (!PHONE.test(values.phone.trim())) errors.phone = "El teléfono no es válido.";
  if (!values.position.trim()) errors.position = "Indica el puesto.";
  if (!values.experience_years.trim()) errors.experience_years = "Indica los años de experiencia.";
  else if (Number.isNaN(years) || years < 0 || years > 60) {
    errors.experience_years = "Debe ser un número entre 0 y 60.";
  }
  if (values.linkedin_url.trim() && !isUrl(values.linkedin_url.trim())) {
    errors.linkedin_url = "Escribe una dirección que empiece por https://";
  }
  if (values.cv_url.trim() && !isUrl(values.cv_url.trim())) {
    errors.cv_url = "Escribe una dirección que empiece por https://";
  }
  return errors;
};

export const toInput = (values: FormValues): CandidateInput => ({
  full_name: values.full_name.trim(),
  email: values.email.trim(),
  phone: values.phone.trim(),
  position: values.position.trim(),
  linkedin_url: values.linkedin_url.trim() || null,
  cv_url: values.cv_url.trim() || null,
  experience_years: Number(values.experience_years),
});

export const toValues = (candidate: Candidate): FormValues => ({
  full_name: candidate.full_name,
  email: candidate.email,
  phone: candidate.phone,
  position: candidate.position,
  linkedin_url: candidate.linkedin_url ?? "",
  cv_url: candidate.cv_url ?? "",
  experience_years: String(candidate.experience_years),
});
