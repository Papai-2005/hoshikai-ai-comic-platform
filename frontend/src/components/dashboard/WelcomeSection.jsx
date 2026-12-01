import { Sparkles, ArrowRight } from 'lucide-react'
import Button from '../ui/Button'

export default function WelcomeSection({ onCreate }) {
  return (
    <section className="relative overflow-hidden rounded-3xl border border-violet-400/20 bg-linear-to-br from-[#29204C] via-[#1B1D3A] to-[#15172B] p-7 md:p-10">
      <div className="pointer-events-none absolute -right-12 -top-16 h-64 w-64 rounded-full bg-violet-500/15 blur-3xl" />

      <div className="relative max-w-2xl">
        <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1.5 text-xs text-violet-300">
          <Sparkles size={14} />
          YOUR CREATIVE UNIVERSE
        </div>

        <h1 className="text-3xl font-bold leading-tight md:text-5xl">
          Every great manga
          <br />
          starts with a story.
        </h1>

        <p className="mt-4 max-w-lg text-sm leading-6 text-gray-300">
          Continue your favourite comic or bring a completely new
          story to life with HOSHIKAI.
        </p>

        <Button className="mt-7" onClick={onCreate}>
          Create New Story
          <ArrowRight size={17} className="ml-2 inline" />
        </Button>
      </div>
    </section>
  )
}