
import { Compass } from 'lucide-react'

export default function StoryDirection({ form, setForm }) {
  return (
    <section className="space-y-5 rounded-2xl border border-white/10 bg-white/3 p-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-indigo-500/15 p-3">
          <Compass className="text-indigo-400" size={21} />
        </div>

        <div>
          <h2 className="font-semibold text-white">Story Direction</h2>
          <p className="text-xs text-gray-400">
            Guide the events of your next chapter.
          </p>
        </div>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-300">
          What should happen next?
        </label>

        <textarea
          value={form.direction}
          onChange={(e) =>
            setForm({ ...form, direction: e.target.value })
          }
          rows={5}
          maxLength={5000}
          placeholder="Describe the next chapter's events, character actions, conflicts, surprises, or important moments..."
          className="w-full resize-y rounded-xl border border-white/10 bg-[#111326] px-4 py-3 text-sm leading-6 text-white outline-none placeholder:text-gray-600 focus:border-violet-500"
        />

        <p className="text-right text-xs text-gray-500">
          {form.direction.length}/5000
        </p>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-300">
          Important events or elements (optional)
        </label>

        <textarea
          value={form.keyEvents}
          onChange={(e) =>
            setForm({ ...form, keyEvents: e.target.value })
          }
          rows={3}
          maxLength={3000}
          placeholder="e.g. The protagonist discovers a hidden power; a new rival appears..."
          className="w-full resize-y rounded-xl border border-white/10 bg-[#111326] px-4 py-3 text-sm leading-6 text-white outline-none placeholder:text-gray-600 focus:border-violet-500"
        />
      </div>
    </section>
  )
}
