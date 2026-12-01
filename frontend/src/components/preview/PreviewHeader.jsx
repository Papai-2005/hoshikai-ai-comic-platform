
import { ArrowLeft, BookOpen } from 'lucide-react';

export default function PreviewHeader({ request, onBack }) {
  return (
    <div className="mb-8">
      <button
        type="button"
        onClick={onBack}
        className="mb-6 flex items-center gap-2 text-sm text-gray-400 hover:text-white"
      >
        <ArrowLeft size={17} />
        Back
      </button>

      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="mb-3 flex items-center gap-2 text-violet-400">
            <BookOpen size={20} />
            <span className="text-sm font-medium">HOSHIKAI STUDIO</span>
          </div>

          <h1 className="text-3xl font-bold text-white sm:text-4xl">
            Comic Preview
          </h1>

          <p className="mt-2 text-gray-400">
            {request.storyTitle} — Chapter {request.chapterNumber}: {request.chapterTitle}
          </p>
        </div>

        <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-2 text-xs font-medium text-amber-300">
          Preview layout only
        </span>
      </div>
    </div>
  );
}
