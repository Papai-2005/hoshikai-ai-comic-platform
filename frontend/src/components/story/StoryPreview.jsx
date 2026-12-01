
import { BookOpen, Sparkles } from 'lucide-react'

export default function StoryPreview({ form, comicId }) {
  return (
    <section className="space-y-4 rounded-2xl border border-violet-500/20 bg-violet-500/6 p-6">
      <div className="flex items-center gap-3">
        <Sparkles className="text-violet-400" size={20} />

        <div>
          <h2 className="font-semibold text-white">Story Preview</h2>
          <p className="text-xs text-gray-400">
            Review your creative direction.
          </p>
        </div>
      </div>

      <div className="space-y-3">
        <h3 className="text-xl font-bold text-white">
          {form.title || 'Untitled Story'}
        </h3>

        <p className="whitespace-pre-wrap text-sm leading-6 text-gray-300">
          {form.storyline || 'Your storyline will appear here.'}
        </p>

        <div className="flex flex-wrap gap-2">
          {[form.genre, form.tone, form.length].filter(Boolean).map((item) => (
            <span
              key={item}
              className="rounded-lg border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-violet-300"
            >
              {item}
            </span>
          ))}
        </div>

        {form.direction && (
          <div className="border-t border-white/10 pt-3">
            <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-violet-300">
              Next Chapter Direction
            </p>
            <p className="whitespace-pre-wrap text-sm text-gray-300">
              {form.direction}
            </p>
          </div>
        )}

        <div className="flex items-center gap-2 border-t border-white/10 pt-3 text-xs text-gray-400">
          <BookOpen size={15} />
          {comicId
            ? `Reference comic connected: ${comicId}`
            : 'No reference comic selected'}
        </div>
      </div>
    </section>
  )
}
