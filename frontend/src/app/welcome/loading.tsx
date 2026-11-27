import { SkeletonDashboard } from "@/components/ui/skeleton";

export default function WelcomeLoading() {
  return <SkeletonDashboard metricCardsCount={4} hasTable={true} />;
}
