import { Upload, PenLine, BookOpen } from 'lucide-react'
import Card from '../ui/Card'

const actions = [
  {
    title: 'Upload Comic',
    description: 'Continue an existing manga.',
    icon: Upload,
    action: 'upload',
  },
  {
    title: 'Write a Story',
    description: 'Create a new storyline.',
    icon: PenLine,
    action: 'story',
  },
  {
    title: 'Explore Library',
    description: 'Browse your comic collection.',
    icon: BookOpen,
    action: 'library',
  },
]

export default function QuickActions({ onAction }) {
  return (
    <section className="space-y-4">
      <h2 className="text-lg font-semibold">Quick Actions</h2>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {actions.map(({ title, description, icon: Icon, action }) => (
          <button
            key={action}
            onClick={() => onAction(action)}
            className="text-left"
          >
            <Card className="h-full transition hover:-translate-y-1 hover:border-violet-400/40">
              <div className="mb-4 inline-flex rounded-xl bg-violet-500/15 p-3">
                <Icon size={22} className="text-violet-400" />
              </div>

              <h3 className="font-semibold">{title}</h3>
              <p className="mt-2 text-sm text-gray-500">{description}</p>
            </Card>
          </button>
        ))}
      </div>
    </section>
  )
}