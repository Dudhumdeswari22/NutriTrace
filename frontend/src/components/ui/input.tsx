import * as React from 'react'
import { cn } from '@/lib/utils'

export interface InputProps
  extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string
  error?: string
  helperText?: string
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, helperText, id, ...props }, ref) => {
    const generatedId = React.useId()
    const inputId = id ?? generatedId

    return (
      <div className="w-full space-y-1.5">
        {label && (
          <label
            htmlFor={inputId}
            className="block font-sans text-sm font-medium text-charcoal"
          >
            {label}
          </label>
        )}
        <input
          id={inputId}
          ref={ref}
          aria-invalid={Boolean(error)}
          className={cn(
            'flex h-11 w-full rounded-xl border bg-white px-3.5 py-2 font-sans text-sm text-charcoal placeholder:text-charcoal/45 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-50',
            error ? 'border-coral' : 'border-charcoal/20',
            className,
          )}
          {...props}
        />
        {error ? (
          <p className="font-sans text-xs font-medium text-coral">{error}</p>
        ) : helperText ? (
          <p className="font-sans text-xs text-charcoal/65">{helperText}</p>
        ) : null}
      </div>
    )
  },
)
Input.displayName = 'Input'
