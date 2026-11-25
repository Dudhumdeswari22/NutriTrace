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
  const [activeId, setActiveId] = React.useState(
    defaultTabId ?? items[0]?.id ?? '',
  )

  const activeTab = items.find((item) => item.id === activeId) ?? items[0]

  return (
    <div className={cn('space-y-4', className)}>
      <div
        role="tablist"
        className="flex flex-wrap gap-2 border-b border-charcoal/12 pb-3"
      >
        {items.map((item) => {
          const isActive = item.id === activeTab?.id
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => setActiveId(item.id)}
              className={cn(
                'rounded-full px-4 py-1.5 font-sans text-sm font-medium transition-colors',
                isActive
                  ? 'bg-coral text-white'
                  : 'border border-charcoal/15 bg-white text-charcoal hover:bg-cream',
              )}
            >
              {item.label}
            </button>
          )
        })}
      </div>
      {activeTab && (
        <div role="tabpanel" className="pt-1">
          {activeTab.content}
        </div>
      )}
    </div>
  )
}
