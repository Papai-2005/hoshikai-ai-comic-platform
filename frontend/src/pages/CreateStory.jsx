
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Save, Sparkles, Loader2, ArrowRight } from 'lucide-react'

import StoryHeader from '../components/story/StoryHeader'
import StoryDetails from '../components/story/StoryDetails'
import StoryPreferences from '../components/story/StoryPreferences'
import StoryDirection from '../components/story/StoryDirection'
import StoryPreview from '../components/story/StoryPreview'

import {
  saveStoryDraft,
  createStoryOnBackend,
} from '../services/storyService'

const initialForm = {
  title: '',
  storyline: '',
  genre: 'Fantasy',
  tone: 'Dark & Epic',
  length: 'medium',
  direction: '',
  keyEvents: '',
}

export default function CreateStory() {
  const navigate = useNavigate()

  const [form, setForm] = useState(initialForm)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)
  const [loading, setLoading] = useState(false)
  const [backendStory, setBackendStory] = useState(null)

  const comicId = sessionStorage.getItem('hoshikai_comic_id')

  const validateForm = () => {
    if (!form.title.trim()) {
      setError('Please enter a story title.')
      return false
    }

    if (!form.storyline.trim()) {
      setError('Please describe your main storyline.')
      return false
    }

    if (form.storyline.trim().length < 30) {
      setError('Please provide at least 30 characters in your storyline.')
      return false
    }

    return true
  }

  const handleSave = () => {
    if (!validateForm()) return

    try {
      const draft = saveStoryDraft({
        ...form,
        comicId: comicId || null,
      })

      setSaved(true)
      setError('')
      console.info('Story draft saved:', draft)
    } catch (err) {
      setError('Unable to save your draft. Please check browser storage.')
      console.error(err)
    }
  }

  const handleGenerateStory = async () => {
    if (!validateForm()) return

    setLoading(true)
    setError('')
    setSaved(false)

    try {
      const result = await createStoryOnBackend({
        ...form,
        comicId: comicId || null,
        creationMode: comicId ? 'continuation' : 'original',
        chapterCount:
          form.length === 'short' ? 1 :
          form.length === 'long' ? 5 : 3,
        genres: [form.genre],
        additionalInstructions: [
          form.direction,
          form.keyEvents ? `Key events: ${form.keyEvents}` : '',
        ].filter(Boolean).join('\n') || null,
      })

      if (!result.id) {
        throw new Error('Backend did not return a saved storyline ID.')
      }

      const storyData = {
        ...result,
        backendId: result.id,
        title: form.title,
        originalForm: form,
        comicId: comicId || null,
      }

      localStorage.setItem(
        'hoshikai_active_story',
        JSON.stringify(storyData)
      )

      setBackendStory(storyData)
      setSaved(true)
    } catch (err) {
      console.error('Story generation failed:', err)

      setError(
        err.response?.data?.detail ||
        err.message ||
        'Unable to generate your story. Please check the backend.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-8 pb-10">
      <StoryHeader />

      {comicId && (
        <div className="rounded-xl border border-green-500/20 bg-green-500/6 p-4">
          <p className="text-sm font-medium text-green-400">
            Reference comic connected
          </p>
          <p className="mt-1 break-all text-xs text-gray-400">
            {comicId}
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[1.4fr_0.9fr]">
        <div className="space-y-6">
          <StoryDetails form={form} setForm={setForm} />
          <StoryPreferences form={form} setForm={setForm} />
          <StoryDirection form={form} setForm={setForm} />

          {error && (
            <p className="rounded-xl border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-400">
              {error}
            </p>
          )}

          {saved && (
            <div className="rounded-xl border border-green-500/20 bg-green-500/10 p-4">
              <p className="font-medium text-green-400">
                {backendStory
                  ? 'Storyline generated and saved successfully!'
                  : 'Story draft saved successfully!'}
              </p>

              <p className="mt-1 text-xs text-gray-400">
                {backendStory
                  ? `Backend Story ID: ${backendStory.backendId}`
                  : 'Your draft is stored locally in this browser.'}
              </p>
            </div>
          )}

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              onClick={handleSave}
              disabled={loading}
              className="flex flex-1 items-center justify-center gap-2 rounded-xl border border-white/10 px-5 py-3.5 text-sm font-semibold text-gray-200 transition hover:bg-white/5 disabled:opacity-50"
            >
              <Save size={18} />
              Save Draft
            </button>

            <button
              type="button"
              onClick={handleGenerateStory}
              disabled={loading}
              className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? (
                <>
                  <Loader2 size={18} className="animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <Sparkles size={18} />
                  Generate Story
                </>
              )}
            </button>

            {backendStory && (
              <button
                type="button"
                onClick={() => navigate('/chapter')}
                className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-sky-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-sky-500"
              >
                Continue to Chapters
                <ArrowRight size={18} />
              </button>
            )}

            <button
              type="button"
              onClick={() => navigate('/')}
              className="rounded-xl border border-white/10 px-5 py-3.5 text-sm font-medium text-gray-300 transition hover:bg-white/5"
            >
              Cancel
            </button>
          </div>
        </div>

        <div className="space-y-6">
          <StoryPreview form={form} comicId={comicId} />

          <div className="rounded-2xl border border-white/10 bg-white/3 p-5">
            <div className="mb-3 flex items-center gap-2">
              <Sparkles size={18} className="text-violet-400" />
              <h3 className="font-semibold text-white">
                Creative Tip
              </h3>
            </div>

            <p className="text-sm leading-6 text-gray-400">
              Describe your characters' motivations, conflicts,
              important events, and emotional direction.
              Specific details help establish a stronger
              creative foundation.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

