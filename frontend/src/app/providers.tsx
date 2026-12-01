"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";
import { AuthProvider } from "@/lib/auth-context";
import { ThemeProvider } from "@/lib/theme-context";
import { TourProvider } from "@/lib/tour-context";
import { MotionProvider } from "@/components/motion";
import { TutorialTour } from "@/components/TutorialTour";

export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60_000,
            gcTime: 300_000,
            refetchOnWindowFocus: false,
            retry: false,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <TourProvider>
            <MotionProvider>
              {children}
              <TutorialTour />
            </MotionProvider>
          </TourProvider>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}
