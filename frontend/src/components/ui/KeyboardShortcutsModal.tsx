"use client";

import { useEffect, useState } from "react";
import { Command, X, Keyboard, Sparkles } from "lucide-react";
import { cn } from "@/components/lib/utils";

interface ShortcutGroup {
  category: string;
  items: {
    keys: string[];
    description: string;
  }[];
}

const SHORTCUT_GROUPS: ShortcutGroup[] = [
  {
    category: "Global Navigation",
    items: [
      { keys: ["⌘", "K"], description: "Open Command Palette / Fast Search" },
      { keys: ["?"], description: "Show Keyboard Shortcuts Guide" },
      { keys: ["Esc"], description: "Close any open dialog, modal, or drawer" },
    ],
  },
  {
    category: "Workflow & Action Shortcuts",
    items: [
      { keys: ["Tab"], description: "Navigate between focusable interactive controls" },
      { keys: ["Enter"], description: "Activate selected link or trigger primary action" },
      { keys: ["Alt", "T"], description: "Toggle Light & Dark theme appearance" },
    ],
  },
];

interface KeyboardShortcutsModalProps {
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
}

export function KeyboardShortcutsModal({
  open: controlledOpen,
  onOpenChange,
}: KeyboardShortcutsModalProps) {
  const [internalOpen, setInternalOpen] = useState(false);
  const isOpen = controlledOpen !== undefined ? controlledOpen : internalOpen;
  const setOpen = (val: boolean) => {
    if (onOpenChange) onOpenChange(val);
    else setInternalOpen(val);
  };

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Ignore if typing inside input, textarea, select, or contenteditable
      const target = e.target as HTMLElement;
      if (
        target.tagName === "INPUT" ||
        target.tagName === "TEXTAREA" ||
        target.tagName === "SELECT" ||
        target.isContentEditable
      ) {
        return;
      }

      if (e.key === "?" && !e.metaKey && !e.ctrlKey) {
        e.preventDefault();
        setOpen(!isOpen);
      } else if (e.key === "Escape" && isOpen) {
        e.preventDefault();
        setOpen(false);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-xs p-4 animate-in fade-in duration-150"
      onClick={() => setOpen(false)}
      role="dialog"
      aria-modal="true"
      aria-label="Keyboard Shortcuts"
    >
      <div
        className="relative w-full max-w-lg rounded-2xl border border-[var(--rsf-border)] bg-[var(--rsf-card)] p-6 shadow-xl space-y-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-[var(--rsf-border)]/60 pb-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--rsf-accent-soft)] text-[var(--rsf-accent-text)]">
              <Keyboard className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-[var(--rsf-text-primary)]">
                Keyboard Shortcuts
              </h3>
              <p className="text-xs text-[var(--rsf-text-secondary)]">
                Navigate the Role Skill Framework with rapid keyboard controls
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setOpen(false)}
            className="flex h-8 w-8 items-center justify-center rounded-lg text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-muted)] hover:text-[var(--rsf-text-primary)]"
            aria-label="Close keyboard shortcuts dialog"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="space-y-5">
          {SHORTCUT_GROUPS.map((group) => (
            <div key={group.category} className="space-y-2.5">
              <h4 className="text-[11px] font-bold uppercase tracking-wider text-[var(--rsf-accent-text)]">
                {group.category}
              </h4>
              <div className="space-y-2">
                {group.items.map((item, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between rounded-lg bg-[var(--rsf-muted)]/50 px-3.5 py-2 text-xs"
                  >
                    <span className="text-[var(--rsf-text-primary)] font-medium">
                      {item.description}
                    </span>
                    <div className="flex items-center gap-1">
                      {item.keys.map((k, kIdx) => (
                        <kbd
                          key={kIdx}
                          className="inline-flex min-w-6 items-center justify-center rounded-md border border-[var(--rsf-border)] bg-[var(--rsf-card)] px-1.5 py-0.5 font-mono text-[11px] font-bold text-[var(--rsf-text-primary)] shadow-xs"
                        >
                          {k}
                        </kbd>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        <div className="border-t border-[var(--rsf-border)]/60 pt-3 text-center">
          <p className="text-[11px] text-[var(--rsf-text-secondary)]">
            Press <kbd className="rounded border border-[var(--rsf-border)] bg-[var(--rsf-muted)] px-1 font-mono text-[10px]">Esc</kbd> anytime to exit.
          </p>
        </div>
      </div>
    </div>
  );
}
