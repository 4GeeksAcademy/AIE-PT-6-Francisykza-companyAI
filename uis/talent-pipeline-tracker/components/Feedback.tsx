import type { FeedbackState } from "@/types";

export default function Feedback({ feedback }: { feedback: FeedbackState | null }) {
  if (!feedback) return null;
  const ok = feedback.type === "success";
  return (
    <p
      role={ok ? "status" : "alert"}
      className={`rounded-lg border px-4 py-2 text-sm ${
        ok ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-red-200 bg-red-50 text-red-800"
      }`}
    >
      {feedback.message}
    </p>
  );
}
