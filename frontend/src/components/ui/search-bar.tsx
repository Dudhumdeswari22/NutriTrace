import * as React from 'react'
import { Search, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'

interface SearchBarProps {
  value: string
  onChange: (value: string) => void
  onSubmit?: (value: string) => void
  placeholder?: string
  buttonLabel?: string
  disabled?: boolean
  className?: string
}

export function SearchBar({
  value,
  onChange,
  onSubmit,
  placeholder = 'Search packaged food, brand, or ingredient...',
  buttonLabel = 'Search',
  disabled = false,
  className,
}: SearchBarProps) {
  function handleFormSubmit(e: React.FormEvent) {
    e.preventDefault()
    onSubmit?.(value)
  }

  return (
    <form
      onSubmit={handleFormSubmit}
      className={cn(
        'flex w-full items-center gap-2 rounded-full border border-charcoal/15 bg-white p-1.5 pl-4 shadow-sm focus-within:ring-2 focus-within:ring-coral',
        className,
      )}
    >
      <Search className="h-4 w-4 shrink-0 text-charcoal/55" />
      <input
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        aria-label={placeholder}
        disabled={disabled}
        className="w-full bg-transparent font-sans text-sm text-charcoal placeholder:text-charcoal/45 focus:outline-none disabled:opacity-60"
      />
      {value && (
        <button
          type="button"
          onClick={() => onChange('')}
          aria-label="Clear search"
          className="rounded-full p-1 text-charcoal/50 hover:bg-cream hover:text-charcoal"
        >
          <X className="h-4 w-4" />
        </button>
      )}
      {onSubmit && (
        <Button type="submit" variant="primary" size="sm" disabled={disabled}>
          {buttonLabel}
        </Button>
      )}
    </form>
  )
}
