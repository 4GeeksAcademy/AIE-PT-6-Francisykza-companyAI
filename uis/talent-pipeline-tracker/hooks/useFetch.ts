"use client";

import { useEffect, useRef, useState } from "react";
import { errorMessage } from "@/lib/api";

interface Result<T> {
  key: string;
  data?: T;
  error?: string;
}

export const useFetch = <T>(key: string, fetcher: () => Promise<T>) => {
  const [result, setResult] = useState<Result<T> | null>(null);
  const [version, setVersion] = useState(0);
  const fetcherRef = useRef(fetcher);
  const fullKey = `${key}#${version}`;

  useEffect(() => {
    fetcherRef.current = fetcher;
  });

  useEffect(() => {
    let cancelled = false;
    fetcherRef
      .current()
      .then((data) => {
        if (!cancelled) setResult({ key: fullKey, data });
      })
      .catch((error) => {
        if (!cancelled) setResult({ key: fullKey, error: errorMessage(error) });
      });
    return () => {
      cancelled = true;
    };
  }, [fullKey]);

  const settled = result?.key === fullKey;

  return {
    data: result?.data,
    error: settled ? result?.error : undefined,
    loading: !settled,
    reload: () => setVersion((v) => v + 1),
    setData: (data: T) => setResult({ key: fullKey, data }),
  };
};
