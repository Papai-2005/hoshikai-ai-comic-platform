
import { Settings2 } from 'lucide-react';

export default function ChapterSettings({ form, setForm }) {
  const update = (field, value) => {
    setForm((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-[#191B33] p-5">
      <div className="mb-5 flex items-center gap-3">
        <Settings2 className="text-violet-400" size={21} />
        <h2 className="font-semibold text-white">Chapter Settings</h2>
      </div>

      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <label className="mb-2 block text-sm text-gray-300">
            Chapter Number
          </label>
          <input
            type="number"
            min="1"
            max="999"
            value={form.chapterNumber}
            onChange={(e) => update('chapterNumber', e.target.value)}
            className="w-full rounded-xl border border-white/10 bg-[#111326] p-3 text-white outline-none focus:border-violet-500"
          />
        </div>

        <div>
          <label className="mb-2 block text-sm text-gray-300">
            Chapter Title
          </label>
          <input
            type="text"
            maxLength={120}
            placeholder="Enter chapter title"
            value={form.chapterTitle}
            onChange={(e) => update('chapterTitle', e.target.value)}
            className="w-full rounded-xl border border-white/10 bg-[#111326] p-3 text-white outline-none focus:border-violet-500"
          />
        </div>
      </div>

      <div className="mt-5">
        <label className="mb-3 block text-sm text-gray-300">
          Chapter Length
        </label>

        <div className="grid grid-cols-3 gap-3">
          {[
            { value: 'short', label: 'Short', pages: '10–15 pages' },
            { value: 'medium', label: 'Medium', pages: '16–25 pages' },
            { value: 'long', label: 'Long', pages: '26–40 pages' },
          ].map((option) => (
            <button
              key={option.value}
              type="button"
              onClick={() => update('length', option.value)}
              className={`rounded-xl border p-3 text-left transition ${
                form.length === option.value
                  ? 'border-violet-500 bg-violet-500/15 text-white'
                  : 'border-white/10 bg-[#111326] text-gray-400 hover:border-violet-400'
              }`}
            >
              <span className="block font-medium">{option.label}</span>
              <span className="mt-1 block text-xs">{option.pages}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
