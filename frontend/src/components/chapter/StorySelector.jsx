
import { BookOpen } from 'lucide-react';

export default function StorySelector({
  stories,
  selectedStoryId,
  onChange,
}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-[#191B33] p-5">
      <div className="mb-4 flex items-center gap-3">
        <BookOpen className="text-violet-400" size={21} />
        <div>
          <h2 className="font-semibold text-white">Select Your Story</h2>
          <p className="text-sm text-gray-400">
            Choose the story for your next chapter.
          </p>
        </div>
      </div>

      {stories.length === 0 ? (
        <p className="text-sm text-amber-300">
          No saved stories found. Create and save a story first.
        </p>
      ) : (
        <select
          value={selectedStoryId}
          onChange={(e) => onChange(e.target.value)}
          className="w-full rounded-xl border border-white/10 bg-[#111326] p-3 text-white outline-none focus:border-violet-500"
        >
          {stories.map((story) => (
            <option key={story.id} value={story.id}>
              {story.title}
            </option>
          ))}
        </select>
      )}

      {stories.length > 0 && (
        <p className="mt-3 text-xs text-gray-500">
          {stories.length} saved {stories.length === 1 ? 'story' : 'stories'} available
        </p>
      )}
    </div>
  );
}
