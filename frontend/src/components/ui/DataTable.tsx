"use client";

import React, { type ReactNode } from "react";
import { ChevronDown, ChevronUp, ChevronsUpDown, ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/components/lib/utils";

export interface Column<T> {
  key: string;
  header: ReactNode;
  width?: string;
  align?: "left" | "center" | "right";
  sortable?: boolean;
  render?: (row: T, index: number) => ReactNode;
}

export interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  keyExtractor: (row: T, index: number) => string | number;
  isLoading?: boolean;
  emptyMessage?: string;
  onRowClick?: (row: T) => void;
  sortColumn?: string;
  sortDirection?: "asc" | "desc";
  onSort?: (key: string) => void;
  // Pagination
  currentPage?: number;
  totalPages?: number;
  pageSize?: number;
  totalRecords?: number;
  onPageChange?: (page: number) => void;
  className?: string;
}

export function DataTable<T>({
  columns,
  data,
  keyExtractor,
  isLoading = false,
  emptyMessage = "No records found.",
  onRowClick,
  sortColumn,
  sortDirection,
  onSort,
  currentPage,
  totalPages,
  pageSize,
  totalRecords,
  onPageChange,
  className,
}: DataTableProps<T>) {
  return (
    <div className={cn("w-full overflow-hidden rounded-card border border-[var(--rsf-border)] bg-[var(--rsf-card)] shadow-xs", className)}>
      <div className="table-responsive">
        <table className="w-full border-collapse text-left text-sm">
          <thead>
            <tr className="border-b border-[var(--rsf-border)] bg-[var(--rsf-muted)]/75">
              {columns.map((col) => {
                const isSorted = sortColumn === col.key;
                return (
                  <th
                    key={col.key}
                    scope="col"
                    style={{ width: col.width }}
                    onClick={() => col.sortable && onSort?.(col.key)}
                    className={cn(
                      "px-4 py-3 text-[11px] font-bold uppercase tracking-wider text-[var(--rsf-text-secondary)] select-none",
                      col.sortable && "cursor-pointer hover:text-[var(--rsf-text-primary)]"
                    )}
                  >
                    <div
                      className={cn(
                        "inline-flex items-center gap-1.5",
                        col.align === "center" && "justify-center",
                        col.align === "right" && "justify-end"
                      )}
                    >
                      <span>{col.header}</span>
                      {col.sortable && (
                        <span className="text-[var(--rsf-text-secondary)]/60">
                          {isSorted ? (
                            sortDirection === "asc" ? (
                              <ChevronUp className="h-3.5 w-3.5 text-[var(--rsf-accent)]" />
                            ) : (
                              <ChevronDown className="h-3.5 w-3.5 text-[var(--rsf-accent)]" />
                            )
                          ) : (
                            <ChevronsUpDown className="h-3.5 w-3.5" />
                          )}
                        </span>
                      )}
                    </div>
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--rsf-border)]/50 text-[var(--rsf-text-primary)]">
            {isLoading ? (
              Array.from({ length: pageSize || 5 }).map((_, rIdx) => (
                <tr key={`skel-${rIdx}`}>
                  {columns.map((col, cIdx) => (
                    <td key={`skel-c-${cIdx}`} className="px-4 py-3.5">
                      <div className="h-4 w-3/4 rounded bg-[var(--rsf-border)]/40 animate-pulse" />
                    </td>
                  ))}
                </tr>
              ))
            ) : data.length === 0 ? (
              <tr>
                <td
                  colSpan={columns.length}
                  className="px-4 py-12 text-center text-sm text-[var(--rsf-text-secondary)]"
                >
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              data.map((row, rIdx) => {
                const key = keyExtractor(row, rIdx);
                return (
                  <tr
                    key={key}
                    onClick={() => onRowClick?.(row)}
                    className={cn(
                      "transition-colors hover:bg-[var(--rsf-accent-soft)]/20",
                      onRowClick && "cursor-pointer"
                    )}
                  >
                    {columns.map((col) => {
                      const value = (row as Record<string, unknown>)[col.key];
                      return (
                        <td
                          key={`${key}-${col.key}`}
                          className={cn(
                            "px-4 py-3.5 text-sm",
                            col.align === "center" && "text-center",
                            col.align === "right" && "text-right"
                          )}
                        >
                          {col.render ? col.render(row, rIdx) : (value as ReactNode)}
                        </td>
                      );
                    })}
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      {totalPages !== undefined && totalPages > 1 && currentPage !== undefined && (
        <div className="flex items-center justify-between border-t border-[var(--rsf-border)] px-4 py-3 text-xs text-[var(--rsf-text-secondary)]">
          <div>
            {totalRecords !== undefined ? (
              <span>Total {totalRecords} records</span>
            ) : (
              <span>Page {currentPage} of {totalPages}</span>
            )}
          </div>
          <div className="flex items-center gap-1">
            <button
              type="button"
              disabled={currentPage <= 1}
              onClick={() => onPageChange?.(currentPage - 1)}
              aria-label="Previous page"
              className="inline-flex h-8 w-8 items-center justify-center rounded-control border border-[var(--rsf-border)] text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)] hover:text-[var(--rsf-text-primary)] disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
            <span className="px-2 font-semibold text-[var(--rsf-text-primary)]">
              {currentPage} / {totalPages}
            </span>
            <button
              type="button"
              disabled={currentPage >= totalPages}
              onClick={() => onPageChange?.(currentPage + 1)}
              aria-label="Next page"
              className="inline-flex h-8 w-8 items-center justify-center rounded-control border border-[var(--rsf-border)] text-[var(--rsf-text-secondary)] hover:bg-[var(--rsf-accent-soft)] hover:text-[var(--rsf-text-primary)] disabled:opacity-40 disabled:pointer-events-none transition-colors cursor-pointer"
            >
              <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
