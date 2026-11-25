import { Link } from 'react-router-dom'
import { SectionHeading } from '@/components/SectionHeading'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

interface PlaceholderPageProps {
  eyebrow: string
  title: string
  description: string
}

export function PlaceholderPage({
  eyebrow,
  title,
  description,
}: PlaceholderPageProps) {
  return (
    <div className="mx-auto max-w-4xl px-4 py-16 sm:px-6">
      <Card>
        <CardContent className="space-y-6 p-8 sm:p-10">
          <SectionHeading
            eyebrow={eyebrow}
            title={title}
            subtitle={description}
          />
          <div className="flex flex-wrap gap-3">
            <Link to="/analyze">
              <Button variant="primary">Analyze a Product</Button>
            </Link>
            <Link to="/">
              <Button variant="outline">Back to Home</Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
