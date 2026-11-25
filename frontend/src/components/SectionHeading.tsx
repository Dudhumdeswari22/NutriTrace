import { cn } from '@/lib/utils'

interface SectionHeadingProps {
  eyebrow?: string
  title: string
  subtitle?: string
  align?: 'left' | 'center'
  className?: string
}

export function SectionHeading({
  eyebrow,
  title,
  subtitle,
  align = 'left',
  className,
}: SectionHeadingProps) {
  return (
    <div
      className={cn(
        'space-y-2',
        align === 'center' && 'mx-auto max-w-2xl text-center',
        className,
      )}
    >
      {eyebrow && (
        <p className="font-sans text-xs font-medium uppercase tracking-widest text-coral">
          {eyebrow}
        </p>
      )}
      <h2 className="font-heading text-3xl font-bold uppercase tracking-tight text-charcoal sm:text-4xl">
        {title}
      </h2>
      {subtitle && (
        <p className="font-sans text-base text-charcoal/75">{subtitle}</p>
      )}
    </div>
  )
}
