"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function LearningStreakDashboardPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/learning/tasks");
  }, [router]);

  return (
    <div className="flex min-h-[50vh] items-center justify-center p-8">
      <div className="text-center">
        <p className="text-sm font-medium text-slate-500 dark:text-zinc-400">
          Redirecting to Development Plan…
        </p>
      </div>
    </div>
  );
}
