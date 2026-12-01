
import { Sparkles, BookOpen } from 'lucide-react';

export default function ChapterPreview({ story, form }) {
  if (!story) return null;

  return (
    <div className="rounded-2xl border border-violet-400/20 bg-linear-to-br from-[#191B33] to-[#241B45] p-5">
      <div className="mb-5 flex items-center gap-3">
        <Sparkles className="text-violet-400" size={21} />
        <h2 className="font-semibold text-white">Request Preview</h2>
      </div>

      <div className="space-y-4">
        <div>
          <p className="text-xs text-gray-400">Selected Story</p>
          <p className="mt-1 font-medium text-white">{story.title}</p>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-xs text-gray-400">Chapter</p>
            <p className="mt-1 text-white">
              {form.chapterNumber || 'Not selected'}
            </p>
          </div>

          <div>
            <p className="text-xs text-gray-400">Length</p>
            <p className="mt-1 capitalize text-white">{form.length}</p>
          </div>
        </div>

        <div>
          <p className="text-xs text-gray-400">Chapter Title</p>
          <p className="mt-1 text-white">
            {form.chapterTitle || 'Untitled Chapter'}
          </p>
        </div>

        <div>
          <p className="text-xs text-gray-400">Instructions</p>
          <p className="mt-1 whitespace-pre-wrap text-sm text-gray-300">
            {form.instructions || 'No instructions added yet.'}
          </p>
        </div>

        <div className="border-t border-white/10 pt-4">
          <div className="flex items-center gap-2 text-sm text-violet-300">
            <BookOpen size={16} />
            Ready to prepare chapter request
          </div>
        </div>
      </div>
    </div>
  );
}
