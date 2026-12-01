
import { ChevronLeft, ChevronRight } from 'lucide-react';

export default function PageNavigator({
  currentPage,
  totalPages,
  onPrevious,
  onNext,
}) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#191B33] p-3">
      <button
        type="button"
        onClick={onPrevious}
        disabled={currentPage === 1}
        className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-300 hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-30"
      >
        <ChevronLeft size={18} />
        Previous
      </button>

      <span className="text-sm text-gray-300">
        Page <strong className="text-white">{currentPage}</strong> of {totalPages}
      </span>

      <button
        type="button"
        onClick={onNext}
        disabled={currentPage === totalPages}
        className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-300 hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-30"
      >
        Next
        <ChevronRight size={18} />
      </button>
    </div>
  );
}
