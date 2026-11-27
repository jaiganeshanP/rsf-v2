"use client";

import { PersonalizedGreeting, type PersonalizedGreetingProps } from "@/components/PersonalizedGreeting";
import type { UserOut } from "@/lib/api";
import type { PersonaKey } from "./types";

export interface GreetingBannerProps {
  user: UserOut | null;
  activePersona: PersonaKey;
  isFresherJourney: boolean;
  onToggleFresherJourney: (enabled: boolean) => void;
}

export function GreetingBanner({
  user,
  activePersona,
  isFresherJourney,
  onToggleFresherJourney,
}: GreetingBannerProps) {
  return (
    <PersonalizedGreeting
      user={user}
      activePersona={activePersona}
      isFresherJourney={isFresherJourney}
      onToggleFresherJourney={onToggleFresherJourney}
      showJourneyToggle={true}
    />
  );
}

export default GreetingBanner;
