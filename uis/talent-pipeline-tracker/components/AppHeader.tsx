import Link from "next/link";

export default function AppHeader() {
  return (
    <header className="border-b border-orange-900/10 bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-3 px-4 py-3">
        <Link href="/" className="leading-tight">
          <span className="block text-lg font-bold text-orange-700">Brasaland</span>
          <span className="block text-xs text-stone-500">Personas y Cultura · Seguimiento de candidaturas</span>
        </Link>
        <Link
          href="/candidates/new"
          className="rounded-lg bg-orange-700 px-4 py-2 text-sm font-semibold text-white hover:bg-orange-800"
        >
          + Nueva candidatura
        </Link>
      </div>
    </header>
  );
}
