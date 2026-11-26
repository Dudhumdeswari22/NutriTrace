import * as React from 'react'
import { cn } from '@/lib/utils'

export interface TabItem {
  id: string
  label: string
  content: React.ReactNode
}

interface TabsProps {
  items: TabItem[]
  defaultTabId?: string
  className?: string
}

export function Tabs({ items, defaultTabId, className }: TabsProps) {
  const baseId = React.useId()
  const [activeId, setActiveId] = React.useState(
    defaultTabId ?? items[0]?.id ?? '',
  )
  const tabRefs = React.useRef<Array<HTMLButtonElement | null>>([])

  const activeTab = items.find((item) => item.id === activeId) ?? items[0]

  function handleKeyDown(e: React.KeyboardEvent<HTMLButtonElement>, index: number) {
    if (items.length === 0) return

    let nextIndex: number | null = null
    if (e.key === 'ArrowRight') {
      nextIndex = (index + 1) % items.length
    } else if (e.key === 'ArrowLeft') {
      nextIndex = (index - 1 + items.length) % items.length
    } else if (e.key === 'Home') {
      nextIndex = 0
    } else if (e.key === 'End') {
      nextIndex = items.length - 1
    }

    if (nextIndex !== null) {
      e.preventDefault()
      const nextItem = items[nextIndex]
      setActiveId(nextItem.id)
      tabRefs.current[nextIndex]?.focus()
    }
  }

  return (
    <div className={cn('space-y-4', className)}>
      <div
        role="tablist"
        aria-orientation="horizontal"
        className="flex flex-wrap gap-2 border-b border-charcoal/12 pb-3"
      >
        {items.map((item, index) => {
          const isActive = item.id === activeTab?.id
          const tabId = `${baseId}-tab-${item.id}`
          const panelId = `${baseId}-panel-${item.id}`

          return (
            <button
              key={item.id}
              ref={(el) => {
                tabRefs.current[index] = el
              }}
              id={tabId}
              type="button"
              role="tab"
              aria-selected={isActive}
              aria-controls={panelId}
              tabIndex={isActive ? 0 : -1}
              onClick={() => setActiveId(item.id)}
              onKeyDown={(e) => handleKeyDown(e, index)}
              className={cn(
                'inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 font-sans text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream',
                isActive
                  ? 'bg-coral text-white shadow-sm'
                  : 'border border-charcoal/15 bg-white text-charcoal hover:bg-cream',
              )}
            >
              {item.label}
            </button>
          )
        })}
      </div>
      {activeTab && (
        <div
          id={`${baseId}-panel-${activeTab.id}`}
          role="tabpanel"
          aria-labelledby={`${baseId}-tab-${activeTab.id}`}
          tabIndex={0}
          className="pt-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral focus-visible:ring-offset-2 focus-visible:ring-offset-cream"
        >
          {activeTab.content}
        </div>
      )}
    </div>
  )
}
