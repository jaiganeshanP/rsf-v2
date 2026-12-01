"use client";

import React from "react";
import { CheckCircle2, Clock, AlertTriangle, XCircle, FileEdit, Archive } from "lucide-react";
import { Badge, type BadgeProps } from "./Badge";

export type EntityStatus =
  | "draft"
  | "pending"
  | "published"
  | "approved"
  | "rejected"
  | "active"
  | "archived"
  | string;

export interface StatusBadgeProps extends Omit<BadgeProps, "variant" | "icon"> {
  status: EntityStatus;
  label?: string;
}

export function StatusBadge({ status, label, className, ...props }: StatusBadgeProps) {
  const norm = String(status || "").toLowerCase().trim();

  let variant: BadgeProps["variant"] = "secondary";
  let icon = <Clock className="h-3 w-3" />;
  const displayLabel = label || status;

  switch (norm) {
    case "approved":
    case "published":
    case "active":
      variant = "success";
      icon = <CheckCircle2 className="h-3 w-3" />;
      break;
    case "pending":
    case "in_review":
    case "needs_review":
      variant = "warning";
      icon = <Clock className="h-3 w-3" />;
      break;
    case "rejected":
    case "failed":
      variant = "danger";
      icon = <XCircle className="h-3 w-3" />;
      break;
    case "draft":
      variant = "default";
      icon = <FileEdit className="h-3 w-3" />;
      break;
    case "archived":
      variant = "outline";
      icon = <Archive className="h-3 w-3" />;
      break;
    default:
      variant = "secondary";
      icon = <Clock className="h-3 w-3" />;
  }

  return (
    <Badge variant={variant} icon={icon} className={className} {...props}>
      <span className="capitalize">{displayLabel}</span>
    </Badge>
  );
}
