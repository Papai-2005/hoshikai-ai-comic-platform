
import { BookOpen, FileText } from 'lucide-react'

export default function StoryDetails({ form, setForm }) {
  return (
    <section className="space-y-5 rounded-2xl border border-white/10 bg-white/3 p-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-violet-500/15 p-3">
          <BookOpen className="text-violet-400" size={21} />
        </div>

        <div>
          <h2 className="font-semibold text-white">Story Details</h2>
          <p className="text-xs text-gray-400">
            Start with the foundation of your story.
          </p>
        </div>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-300">
          Story Title *
        </label>

        <input
          type="text"
          value={form.title}
          onChange={(e) =>
            setForm({ ...form, title: e.target.value })
          }
          maxLength={120}
          placeholder="e.g. The Last Star Guardian"
          className="w-full rounded-xl border border-white/10 bg-[#111326] px-4 py-3 text-sm text-white outline-none transition placeholder:text-gray-600 focus:border-violet-500"
        />

        <p className="text-right text-xs text-gray-500">
          {form.title.length}/120
        </p>
      </div>

      <div className="space-y-2">
        <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
          <FileText size={16} />
          Main Storyline *
        </label>

        <textarea
          value={form.storyline}
          onChange={(e) =>
            setForm({ ...form, storyline: e.target.value })
          }
          rows={7}
          maxLength={10000}
          placeholder="Describe your story, characters, world, conflicts, and what you want to happen..."
          className="w-full resize-y rounded-xl border border-white/10 bg-[#111326] px-4 py-3 text-sm leading-6 text-white outline-none transition placeholder:text-gray-600 focus:border-violet-500"
        />

        <p className="text-right text-xs text-gray-500">
          {form.storyline.length}/10000
        </p>
      </div>
    </section>
  )
}
