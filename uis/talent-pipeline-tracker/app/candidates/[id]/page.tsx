import { Suspense } from "react";
import CandidateDetailView from "@/components/CandidateDetailView";
import LoadingState from "@/components/LoadingState";

export default async function CandidatePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return (
    <Suspense fallback={<LoadingState label="Cargando candidatura…" />}>
      <CandidateDetailView id={id} />
    </Suspense>
  );
}
