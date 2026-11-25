import { AlertTriangle, Inbox, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/lib/utils'

interface StateProps {
  title: string
  description?: string
  className?: string
}

export function LoadingState({
  title = 'Analyzing product...',
  description,
  className,
}: StateProps) {
  return (
    <Card className={cn('border-dashed', className)}>
      <CardContent className="flex flex-col items-center justify-center gap-3 py-10 text-center">
        <Loader2 className="h-8 w-8 animate-spin text-coral" />
        <p className="font-heading text-lg font-bold uppercase text-charcoal">
          {title}
        </p>
        {description && (
          <p className="max-w-md font-sans text-sm text-charcoal/70">
            {description}
          </p>
        )}
      </CardContent>
    </Card>
  )
}

export function EmptyState({
  title,
  description,
  actionLabel,
  onAction,
  className,
}: StateProps & { actionLabel?: string; onAction?: () => void }) {
  return (
    <Card className={cn('border-dashed', className)}>
      <CardContent className="flex flex-col items-center justify-center gap-3 py-10 text-center">
        <span className="flex h-12 w-12 items-center justify-center rounded-full bg-cream text-charcoal/70">
          <Inbox className="h-6 w-6" />
        </span>
        <p className="font-heading text-lg font-bold uppercase text-charcoal">
          {title}
        </p>
        {description && (
          <p className="max-w-md font-sans text-sm text-charcoal/70">
            {description}
          </p>
        )}
        {actionLabel && onAction && (
          <Button variant="outline" size="sm" onClick={onAction}>
            {actionLabel}
          </Button>
        )}
      </CardContent>
    </Card>
  )
}

export function ErrorState({
  title,
  description,
  retryLabel = 'Try Again',
  onRetry,
  className,
}: StateProps & { retryLabel?: string; onRetry?: () => void }) {
  return (
    <Card className={cn('border-coral/40 bg-white', className)}>
      <CardContent className="flex flex-col items-center justify-center gap-3 py-10 text-center">
        <span className="flex h-12 w-12 items-center justify-center rounded-full bg-coral/15 text-coral">
          <AlertTriangle className="h-6 w-6" />
        </span>
        <p className="font-heading text-lg font-bold uppercase text-charcoal">
          {title}
        </p>
        {description && (
          <p className="max-w-md font-sans text-sm text-charcoal/75">
            {description}
          </p>
        )}
        {onRetry && (
          <Button variant="primary" size="sm" onClick={onRetry}>
            {retryLabel}
          </Button>
        )}
      </CardContent>
    </Card>
  )
}
