
import { Palette, Settings2 } from 'lucide-react'

const genres = [
  'Action',
  'Adventure',
  'Fantasy',
  'Romance',
  'Sci-Fi',
  'Horror',
  'Mystery',
  'Comedy',
  'Drama',
  'Slice of Life',
]

const tones = [
  'Dark & Epic',
  'Emotional',
  'Lighthearted',
  'Inspirational',
  'Suspenseful',
  'Mysterious',
]

const lengths = [
  { label: 'Short', value: 'short', description: '10–15 pages' },
  { label: 'Medium', value: 'medium', description: '16–25 pages' },
  { label: 'Long', value: 'long', description: '26–40 pages' },
]

export default function StoryPreferences({ form, setForm }) {
  const update = (key, value) => {
    setForm({ ...form, [key]: value })
  }

  return (
    <section className="space-y-6 rounded-2xl border border-white/10 bg-white/3 p-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-sky-500/15 p-3">
          <Palette className="text-sky-400" size={21} />
        </div>

        <div>
          <h2 className="font-semibold text-white">Creative Preferences</h2>
          <p className="text-xs text-gray-400">
            Define the atmosphere of your manga.
          </p>
        </div>
      </div>

      <div className="space-y-3">
        <label className="text-sm font-medium text-gray-300">
          Story Genre *
        </label>

        <div className="flex flex-wrap gap-2">
          {genres.map((genre) => (
            <button
              key={genre}
              type="button"
              onClick={() => update('genre', genre)}
              className={`rounded-xl border px-4 py-2 text-sm transition ${
                form.genre === genre
                  ? 'border-violet-500 bg-violet-500/20 text-violet-300'
                  : 'border-white/10 bg-white/3 text-gray-400 hover:border-violet-400/50'
              }`}
            >
              {genre}
            </button>
          ))}
        </div>
      </div>

      <div className="space-y-3">
        <label className="text-sm font-medium text-gray-300">
          Story Tone *
        </label>

        <select
          value={form.tone}
          onChange={(e) => update('tone', e.target.value)}
          className="w-full rounded-xl border border-white/10 bg-[#111326] px-4 py-3 text-sm text-white outline-none focus:border-violet-500"
        >
          {tones.map((tone) => (
            <option key={tone} value={tone}>
              {tone}
            </option>
          ))}
        </select>
      </div>

      <div className="space-y-3">
        <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
          <Settings2 size={16} />
          Chapter Length
        </label>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          {lengths.map((length) => (
            <button
              key={length.value}
              type="button"
              onClick={() => update('length', length.value)}
              className={`rounded-xl border p-4 text-left transition ${
                form.length === length.value
                  ? 'border-violet-500 bg-violet-500/15'
                  : 'border-white/10 bg-white/3 hover:border-violet-400/50'
              }`}
            >
              <p className="text-sm font-semibold text-white">
                {length.label}
              </p>
              <p className="mt-1 text-xs text-gray-400">
                {length.description}
              </p>
            </button>
          ))}
        </div>
      </div>
    </section>
  )
}
