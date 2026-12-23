// Adapted from the shadcn/ui new-york-v4 registry. See public/notices.txt.
import type { ComponentProps } from "react"

export function Input({ className = "", ...props }: ComponentProps<"input">) {
  return <input data-slot="input" className={"w-full min-w-0 rounded-lg border px-3 h-12 text-base shadow-xs " + className} {...props} />
}

export function Skeleton({ className = "", ...props }: ComponentProps<"div">) {
  return <div data-slot="skeleton" aria-hidden className={"rounded-md bg-muted " + className} {...props} />
}
