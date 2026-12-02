import { STAGE_OPTIONS, STATUS_OPTIONS, labelFor, styleFor } from "@/lib/labels";

export function StatusBadge({ value }: { value: string }) {
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${styleFor(STATUS_OPTIONS, value)}`}>
      {labelFor(STATUS_OPTIONS, value)}
    </span>
  );
}

export function StageBadge({ value }: { value: string }) {
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${styleFor(STAGE_OPTIONS, value)}`}>
      {labelFor(STAGE_OPTIONS, value)}
    </span>
  );
}
