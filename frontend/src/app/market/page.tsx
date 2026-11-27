"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function MarketRedirect() {
  const router = useRouter();
  useEffect(() => {
    router.replace("/market-data");
  }, [router]);

  return (
    <div className="p-8 text-center text-sm text-slate-500">
      Loading Market Intelligence...
    </div>
  );
}

