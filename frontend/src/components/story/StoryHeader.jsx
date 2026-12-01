
import { Sparkles, ArrowLeft } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function StoryHeader() {
  const navigate = useNavigate()

  return (
    <div className="space-y-5">
      <button
        onClick={() => navigate('/')}
        className="flex items-center gap-2 text-sm text-gray-400 hover:text-white"
      >
        <ArrowLeft size={17} />
        Back to Dashboard
      </button>

      <div>
        <div className="mb-3 flex items-center gap-2 text-violet-400">
          <Sparkles size={18} />
          <span className="text-xs font-semibold uppercase tracking-widest">
            HOSHIKAI Creative Studio
          </span>
        </div>

        <h1 className="text-3xl font-bold text-white">
          Create Your Story
        </h1>

        <p className="mt-3 max-w-2xl text-sm leading-6 text-gray-400">
          Bring your imagination to life. Describe your story,
          choose your creative direction, and prepare your next
          manga chapter.
        </p>
      </div>
    </div>
  )
}
