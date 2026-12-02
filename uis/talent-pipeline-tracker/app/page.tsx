import { Suspense } from "react";
import CandidateListView from "@/components/CandidateListView";
import LoadingState from "@/components/LoadingState";

export default function HomePage() {
  return (
    <Suspense fallback={<LoadingState label="Cargando candidaturas…" />}>
      <CandidateListView />
    </Suspense>
  );
}
