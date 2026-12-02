import { request } from "@/lib/api";
import type {
  Candidate,
  CandidateInput,
  CandidatePatch,
  ListFilters,
  Note,
  Paginated,
} from "@/types";

export const PAGE_SIZE = 12;

const toQuery = (filters: ListFilters) => {
  const params = new URLSearchParams();
  if (filters.status) params.set("status", filters.status);
  if (filters.stage) params.set("stage", filters.stage);
  if (filters.search) params.set("search", filters.search);
  params.set("page", String(filters.page));
  params.set("limit", String(PAGE_SIZE));
  return params.toString();
};

const recordPath = (id: string) => `/records/${encodeURIComponent(id)}`;
const jsonBody = (body: unknown) => JSON.stringify(body);

export const getCandidates = (filters: ListFilters) =>
  request<Paginated<Candidate>>(`/records?${toQuery(filters)}`);

export const getCandidate = (id: string) => request<Candidate>(recordPath(id));

export const createCandidate = (input: CandidateInput) =>
  request<Candidate>("/records", { method: "POST", body: jsonBody(input) });

export const replaceCandidate = (id: string, input: CandidateInput) =>
  request<Candidate>(recordPath(id), { method: "PUT", body: jsonBody(input) });

export const patchCandidate = (id: string, patch: CandidatePatch) =>
  request<Candidate>(recordPath(id), { method: "PATCH", body: jsonBody(patch) });

export const getNotes = async (id: string) => {
  const response = await request<{ data: Note[] }>(`${recordPath(id)}/notes`);
  return response.data;
};

export const addNote = (id: string, content: string) =>
  request<Note>(`${recordPath(id)}/notes`, { method: "POST", body: jsonBody({ content }) });

export const deleteNote = (id: string, noteId: string) =>
  request<void>(`${recordPath(id)}/notes/${encodeURIComponent(noteId)}`, { method: "DELETE" });
