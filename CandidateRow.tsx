import Link from "next/link";
import { StageBadge, StatusBadge } from "@/components/Badge";
import type { Candidate } from "@/types";

export default function CandidateRow({ candidate, from }: { candidate: Candidate; from: string }) {
  const href = from ? `/candidates/${candidate.id}?from=${encodeURIComponent(from)}` : `/candidates/${candidate.id}`;
  return (
    <li>
      <Link
        href={href}
        className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-stone-200 bg-white p-4 hover:border-orange-300 hover:shadow-sm"
      >
        <div className="min-w-0">
          <p className="truncate font-semibold">{candidate.full_name}</p>
          <p className="truncate text-sm text-stone-500">{candidate.position}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <StatusBadge value={candidate.status} />
          <StageBadge value={candidate.stage} />
        </div>
      </Link>
    </li>
  );
}
