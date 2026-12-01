
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  ArrowLeft,
  Save,
  Sparkles,
  Loader2,
  ArrowRight,
} from 'lucide-react'

import StorySelector from '../components/chapter/StorySelector'
import ChapterSettings from '../components/chapter/ChapterSettings'
import ChapterInstructions from '../components/chapter/ChapterInstructions'
import ChapterPreview from '../components/chapter/ChapterPreview'

import {
  getSavedStories,
  saveChapterRequest,
  createChapterPlan,
} from '../services/chapterService'

function getAvailableStories() {
  const drafts = getSavedStories()

  let activeStory = null

  try {
    activeStory = JSON.parse(
      localStorage.getItem('hoshikai_active_story') || 'null'
    )
  } catch {
    activeStory = null
  }

  const stories = [...drafts]

  if (activeStory) {
    const activeId = activeStory.backendId || activeStory.id

    const alreadyExists = stories.some(
      (story) =>
        (story.backendId || story.id) === activeId
    )

    if (!alreadyExists) {
      stories.unshift(activeStory)
    }
  }

  return stories.map((story) => ({
    ...story,
    id: story.id || story.backendId,
  }))
}

function buildStorylineDraft(story) {
  const raw = story.backendStoryline

  if (!raw || typeof raw !== 'object') {
    throw new Error(
      'The backend storyline data is missing. Please generate the story again.'
    )
  }

  const requiredFields = [
    'title',
    'logline',
    'synopsis',
    'central_conflict',
    'themes',
    'planned_ending',
  ]

  const missingFields = requiredFields.filter((field) => {
    const value = raw[field]

    if (Array.isArray(value)) return value.length === 0
    return typeof value !== 'string' || !value.trim()
  })

  if (missingFields.length > 0) {
    throw new Error(
      `The generated storyline is missing required fields: ${missingFields.join(', ')}. Please regenerate your storyline.`
    )
  }

  return {
    title: raw.title,
    logline: raw.logline,
    synopsis: raw.synopsis,
    central_conflict: raw.central_conflict,
    themes: raw.themes,
    character_arcs: Array.isArray(raw.character_arcs)
      ? raw.character_arcs
      : [],
    unresolved_threads_to_address: Array.isArray(
      raw.unresolved_threads_to_address
    )
      ? raw.unresolved_threads_to_address
      : [],
    planned_ending: raw.planned_ending,
    continuity_notes: Array.isArray(raw.continuity_notes)
      ? raw.continuity_notes
      : [],
    content_mode: raw.content_mode || 'general',
  }
}

const initialForm = {
  chapterNumber: '1',
  chapterTitle: '',
  length: 'medium',
  previousSummary: '',
  instructions: '',
  keyEvents: '',
}

export default function GenerateChapter() {
  const navigate = useNavigate()

  const [stories] = useState(() => getAvailableStories())

  const [selectedStoryId, setSelectedStoryId] = useState(
    () => getAvailableStories()[0]?.id || ''
  )

  const [form, setForm] = useState(initialForm)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [chapterPlan, setChapterPlan] = useState(null)

  const selectedStory = useMemo(
    () =>
      stories.find(
        (story) => story.id === selectedStoryId
      ) || null,
    [stories, selectedStoryId]
  )

  const backendStoryId = selectedStory?.backendId ||
    (selectedStory?.backendStoryline ? selectedStory?.id : null)

  const handleSave = () => {
    setError('')
    setMessage('')

    if (!selectedStory) {
      setError('Please select a saved story first.')
      return
    }

    const chapterNumber = Number(form.chapterNumber)

    if (
      !Number.isInteger(chapterNumber) ||
      chapterNumber < 1 ||
      chapterNumber > 999
    ) {
      setError('Enter a valid chapter number between 1 and 999.')
      return
    }

    if (!form.chapterTitle.trim()) {
      setError('Please enter a chapter title.')
      return
    }

    if (!form.instructions.trim()) {
      setError('Please describe what should happen in this chapter.')
      return
    }

    try {
      const savedRequest = saveChapterRequest({
        storyId: selectedStory.id,
        backendStoryId: backendStoryId || null,
        storyTitle: selectedStory.title,
        comicId: selectedStory.comicId || null,
        chapterNumber,
        chapterTitle: form.chapterTitle.trim(),
        length: form.length,
        previousSummary: form.previousSummary.trim(),
        instructions: form.instructions.trim(),
        keyEvents: form.keyEvents.trim(),
      })

      setMessage(
        `Chapter request saved locally. Request ID: ${savedRequest.id}`
      )
    } catch (err) {
      setError(
        'Unable to save the chapter request. Check browser storage and try again.'
      )
    }
  }

  const handleGeneratePlan = async () => {
    setError('')
    setMessage('')
    setChapterPlan(null)

    if (!selectedStory) {
      setError('Please select a saved story first.')
      return
    }

    if (!backendStoryId) {
      setError(
        'This is a local-only draft. Generate and save the storyline through the backend before creating a chapter plan.'
      )
      return
    }

    const chapterNumber = Number(form.chapterNumber)

    if (
      !Number.isInteger(chapterNumber) ||
      chapterNumber < 1 ||
      chapterNumber > 999
    ) {
      setError('Enter a valid chapter number between 1 and 999.')
      return
    }

    if (!form.chapterTitle.trim()) {
      setError('Please enter a chapter title.')
      return
    }

    if (!form.instructions.trim()) {
      setError('Please describe what should happen in this chapter.')
      return
    }

    setLoading(true)

    try {
      const storyline = buildStorylineDraft(selectedStory)

      const additionalInstructions = [
        `Chapter number: ${chapterNumber}`,
        `Chapter title: ${form.chapterTitle.trim()}`,
        `Requested length: ${form.length}`,
        form.previousSummary.trim()
          ? `Previous chapter summary: ${form.previousSummary.trim()}`
          : '',
        `Chapter instructions: ${form.instructions.trim()}`,
        form.keyEvents.trim()
          ? `Key events: ${form.keyEvents.trim()}`
          : '',
      ]
        .filter(Boolean)
        .join('\n\n')

      const result = await createChapterPlan({
        storylineId: backendStoryId,
        storyline,
        chapterCount: 1,
        language: 'English',
        additionalInstructions,
      })

      setChapterPlan(result)

      const savedRequest = saveChapterRequest({
        storyId: selectedStory.id,
        backendStoryId,
        storyTitle: selectedStory.title,
        comicId: selectedStory.comicId || null,
        chapterNumber,
        chapterTitle: form.chapterTitle.trim(),
        length: form.length,
        previousSummary: form.previousSummary.trim(),
        instructions: form.instructions.trim(),
        keyEvents: form.keyEvents.trim(),
        backendChapterPlan: result.chapter_plan,
        provider: result.provider,
        model: result.model,
        status: 'planned',
      })

      setMessage(
        `Chapter plan generated and saved successfully! Request ID: ${savedRequest.id}`
      )

      localStorage.setItem(
        'hoshikai_active_chapter_plan',
        JSON.stringify({
          ...result,
          localRequestId: savedRequest.id,
          chapterNumber,
          chapterTitle: form.chapterTitle.trim(),
          storyId: backendStoryId,
        })
      )
    } catch (err) {
      console.error('Chapter planning failed:', err)

      setError(
        err.response?.data?.detail ||
        err.message ||
        'Unable to generate the chapter plan. Check your backend.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#111326] px-4 py-8 text-white sm:px-6 lg:px-10">
      <div className="mx-auto max-w-6xl">

        <button
          type="button"
          onClick={() => navigate('/')}
          className="mb-6 flex items-center gap-2 text-sm text-gray-400 transition hover:text-white"
        >
          <ArrowLeft size={17} />
          Back to Dashboard
        </button>

        <div className="mb-8">
          <div className="mb-3 flex items-center gap-2 text-violet-400">
            <Sparkles size={20} />
            <span className="text-sm font-medium">
              HOSHIKAI STUDIO
            </span>
          </div>

          <h1 className="text-3xl font-bold sm:text-4xl">
            Chapter Generation
          </h1>

          <p className="mt-3 max-w-2xl text-gray-400">
            Continue your story by configuring the next chapter.
            Shape the events, direction, and length of your manga.
          </p>
        </div>

        {stories.length === 0 ? (
          <div className="rounded-2xl border border-amber-400/20 bg-amber-400/5 p-6">
            <h2 className="font-semibold text-amber-300">
              No saved stories found
            </h2>

            <p className="mt-2 text-sm text-gray-400">
              Generate and save a storyline before preparing a chapter.
            </p>

            <button
              type="button"
              onClick={() => navigate('/story')}
              className="mt-4 rounded-xl bg-violet-600 px-5 py-2.5 text-sm font-medium hover:bg-violet-500"
            >
              Create a Story
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            <StorySelector
              stories={stories}
              selectedStoryId={selectedStoryId}
              onChange={(id) => {
                setSelectedStoryId(id)
                setMessage('')
                setError('')
                setChapterPlan(null)
              }}
            />

            {selectedStory && (
              <>
                <div className="rounded-2xl border border-white/10 bg-[#191B33] p-5">
                  <p className="mb-2 text-xs uppercase tracking-wider text-gray-400">
                    Storyline
                  </p>

                  <p className="text-sm leading-7 text-gray-300">
                    {typeof selectedStory.storyline === 'string'
                      ? selectedStory.storyline
                      : selectedStory.backendStoryline?.synopsis ||
                        selectedStory.backendStoryline?.logline ||
                        'Backend storyline loaded.'}
                  </p>

                  <div className="mt-4 flex flex-wrap gap-2">
                    {[
                      selectedStory.genre,
                      selectedStory.tone,
                    ]
                      .filter(Boolean)
                      .map((item) => (
                        <span
                          key={item}
                          className="rounded-full border border-violet-400/20 bg-violet-500/10 px-3 py-1 text-xs text-violet-300"
                        >
                          {item}
                        </span>
                      ))}
                  </div>

                  <p className="mt-4 text-xs text-gray-500">
                    {backendStoryId
                      ? 'Backend storyline connected'
                      : 'Local draft — backend generation required'}
                  </p>
                </div>

                <ChapterSettings
                  form={form}
                  setForm={setForm}
                />

                <ChapterInstructions
                  form={form}
                  setForm={setForm}
                />

                <ChapterPreview
                  story={selectedStory}
                  form={form}
                />

                {error && (
                  <div className="rounded-xl border border-red-400/20 bg-red-400/10 p-4 text-sm text-red-300">
                    {error}
                  </div>
                )}

                {message && (
                  <div className="wrap-break-word rounded-xl border border-green-400/20 bg-green-400/10 p-4 text-sm text-green-300">
                    {message}
                    <p className="mt-2 text-xs text-gray-400">
                      {chapterPlan
                        ? 'The chapter plan is stored in the backend.'
                        : 'This request is stored locally.'}
                    </p>
                  </div>
                )}

                {chapterPlan && (
                  <div className="rounded-2xl border border-violet-400/20 bg-violet-500/5 p-5">
                    <div className="flex items-center gap-2">
                      <Sparkles
                        size={18}
                        className="text-violet-400"
                      />
                      <h3 className="font-semibold text-white">
                        Chapter Plan Generated
                      </h3>
                    </div>

                    <p className="mt-2 text-sm text-gray-400">
                      Your chapter plan was returned by the backend.
                      You can continue to the preview page.
                    </p>

                    <p className="mt-3 text-xs text-gray-500">
                      Provider: {chapterPlan.provider || 'Configured provider'}
                      {chapterPlan.model
                        ? ` · Model: ${chapterPlan.model}`
                        : ''}
                    </p>
                  </div>
                )}

                <div className="flex flex-col justify-end gap-3 sm:flex-row">
                  <button
                    type="button"
                    onClick={() => navigate('/story')}
                    className="rounded-xl border border-white/10 px-6 py-3 text-sm text-gray-300 transition hover:bg-white/5"
                  >
                    Edit Story
                  </button>

                  <button
                    type="button"
                    onClick={handleSave}
                    disabled={loading}
                    className="flex items-center justify-center gap-2 rounded-xl border border-white/10 px-6 py-3 text-sm font-semibold text-gray-200 transition hover:bg-white/5 disabled:opacity-50"
                  >
                    <Save size={17} />
                    Save Local Request
                  </button>

                  <button
                    type="button"
                    onClick={handleGeneratePlan}
                    disabled={loading}
                    className="flex items-center justify-center gap-2 rounded-xl bg-violet-600 px-6 py-3 text-sm font-semibold transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {loading ? (
                      <>
                        <Loader2
                          size={17}
                          className="animate-spin"
                        />
                        Generating Plan...
                      </>
                    ) : (
                      <>
                        <Sparkles size={17} />
                        Generate Chapter Plan
                      </>
                    )}
                  </button>

                  {chapterPlan && (
                    <button
                      type="button"
                      onClick={() => navigate('/preview')}
                      className="flex items-center justify-center gap-2 rounded-xl border border-violet-400/30 px-6 py-3 text-sm font-semibold text-violet-300 transition hover:bg-violet-500/10"
                    >
                      Preview Comic
                      <ArrowRight size={17} />
                    </button>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

