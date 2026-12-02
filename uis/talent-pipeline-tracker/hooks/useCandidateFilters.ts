"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import type { ListFilters } from "@/types";

export const useCandidateFilters = () => {
  const searchParams = useSearchParams();
  const pathname = usePathname();
  const router = useRouter();

  const filters: ListFilters = {
    status: searchParams.get("status") ?? "",
    stage: searchParams.get("stage") ?? "",
    search: searchParams.get("search") ?? "",
    page: Math.max(1, Number(searchParams.get("page")) || 1),
  };

  const update = (changes: Partial<ListFilters>) => {
    const params = new URLSearchParams(searchParams.toString());
    if (!("page" in changes)) params.delete("page");
    Object.entries(changes).forEach(([key, value]) => {
      if (value === "" || value === undefined || (key === "page" && value === 1)) params.delete(key);
      else params.set(key, String(value));
    });
    const query = params.toString();
    router.replace(query ? `${pathname}?${query}` : pathname, { scroll: false });
  };

  const clear = () => router.replace(pathname, { scroll: false });

  return { filters, update, clear, query: searchParams.toString() };
};
