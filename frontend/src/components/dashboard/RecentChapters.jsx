import { BookOpen, Sparkles } from 'lucide-react'
import Card from '../ui/Card'

export default function RecentChapters({ chapters }) {
  return (
    <section className="space-y-4">
      <div>
        <h2 className="text-lg font-semibold">Recent Chapters</h2>
        <p className="mt-1 text-sm text-gray-500">
          Your latest generated manga chapters.
        </p>
      </div>

      {chapters.length === 0 ? (
        <Card className="flex min-h-44 flex-col items-center justify-center text-center">
          <div className="rounded-2xl bg-sky-500/10 p-4">
            <BookOpen size={27} className="text-sky-400" />
          </div>

          <h3 className="mt-4 font-medium">No chapters generated</h3>

          <p className="mt-2 text-sm text-gray-500">
            Your completed chapters will appear here.
          </p>
        </Card>
      ) : (
        <div className="space-y-3">
          {chapters.map((chapter) => (
            <Card key={chapter.id} className="flex items-center gap-3">
              <Sparkles className="shrink-0 text-violet-400" />
              <div>
                <h3 className="font-medium">{chapter.title}</h3>
                <p className="text-xs text-gray-500">
                  {chapter.projectTitle}
                </p>
              </div>
            </Card>
          ))}
        </div>
      )}
    </section>
  )
}