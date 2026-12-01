
import { MessageSquareText } from 'lucide-react';

export default function ChapterInstructions({ form, setForm }) {
  const update = (field, value) => {
    setForm((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-[#191B33] p-5">
      <div className="mb-5 flex items-center gap-3">
        <MessageSquareText className="text-violet-400" size={21} />
        <h2 className="font-semibold text-white">
          Chapter Instructions
        </h2>
      </div>

      <div className="space-y-5">
        <div>
          <label className="mb-2 block text-sm text-gray-300">
            Previous Chapter Summary
          </label>
          <textarea
            rows={4}
            maxLength={5000}
            placeholder="Summarize what happened in the previous chapter..."
            value={form.previousSummary}
            onChange={(e) => update('previousSummary', e.target.value)}
            className="w-full resize-y rounded-xl border border-white/10 bg-[#111326] p-3 text-white outline-none focus:border-violet-500"
          />
          <p className="mt-1 text-right text-xs text-gray-500">
            {form.previousSummary.length}/5000
          </p>
        </div>

        <div>
          <label className="mb-2 block text-sm text-gray-300">
            What should happen in this chapter?
          </label>
          <textarea
            rows={5}
            maxLength={5000}
            placeholder="Describe the events, conflicts, twists, and developments..."
            value={form.instructions}
            onChange={(e) => update('instructions', e.target.value)}
            className="w-full resize-y rounded-xl border border-white/10 bg-[#111326] p-3 text-white outline-none focus:border-violet-500"
          />
          <p className="mt-1 text-right text-xs text-gray-500">
            {form.instructions.length}/5000
          </p>
        </div>

        <div>
          <label className="mb-2 block text-sm text-gray-300">
            Important Events (Optional)
          </label>
          <textarea
            rows={3}
            maxLength={3000}
            placeholder="Enter important events, one per line..."
            value={form.keyEvents}
            onChange={(e) => update('keyEvents', e.target.value)}
            className="w-full resize-y rounded-xl border border-white/10 bg-[#111326] p-3 text-white outline-none focus:border-violet-500"
          />
        </div>
      </div>
    </div>
  );
}
