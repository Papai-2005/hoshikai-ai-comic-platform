
import { ImagePlus } from 'lucide-react';

export default function MangaPage({ request, pageNumber }) {
  const panels = [
    {
      number: 1,
      title: 'Opening Scene',
      description: `The beginning of ${request.chapterTitle || 'the chapter'}.`,
      height: 'h-40',
    },
    {
      number: 2,
      title: 'Story Development',
      description: 'A key moment develops the chapter storyline.',
      height: 'h-32',
    },
    {
      number: 3,
      title: 'Character Moment',
      description: 'Character reactions and dialogue will appear here.',
      height: 'h-36',
    },
    {
      number: 4,
      title: 'Final Scene',
      description: 'A dramatic moment leads into the next page.',
      height: 'h-40',
    },
  ];

  return (
    <div className="mx-auto w-full max-w-2xl border border-gray-300 bg-[#F7F4EE] p-4 shadow-2xl sm:p-6">
      <div className="mb-4 flex items-center justify-between border-b-2 border-gray-800 pb-3 text-gray-900">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest">
            {request.storyTitle}
          </p>
          <h2 className="mt-1 text-lg font-black">
            {request.chapterTitle || `Chapter ${request.chapterNumber}`}
          </h2>
        </div>

        <span className="text-xs font-bold">
          PAGE {pageNumber}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {panels.map((panel) => (
          <div
            key={panel.number}
            className={`${panel.height} flex flex-col items-center justify-center border-2 border-gray-800 bg-[#E8E3DA] p-3 text-center text-gray-700 ${
              panel.number === 1 ? 'col-span-2' : ''
            }`}
          >
            <ImagePlus size={27} className="mb-2 text-gray-500" />

            <p className="text-sm font-black uppercase">
              {panel.title}
            </p>

            <p className="mt-2 text-xs leading-5 text-gray-600">
              {panel.description}
            </p>

            <span className="mt-2 text-[10px] font-semibold uppercase tracking-wider text-gray-500">
              Artwork placeholder
            </span>
          </div>
        ))}
      </div>

      <div className="mt-4 border-t-2 border-gray-800 pt-3 text-center text-[10px] font-bold uppercase tracking-widest text-gray-600">
        HOSHIKAI • Comic Preview
      </div>
    </div>
  );
}
