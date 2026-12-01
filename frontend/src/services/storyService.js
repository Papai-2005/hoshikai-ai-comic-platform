import axios from 'axios'

const STORAGE_KEY = 'hoshikai_story_drafts'
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

function getStoredDrafts() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
  } catch {
    return []
  }
}

function saveStoredDrafts(drafts) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(drafts))
}

// Existing local draft functionality
export function saveStoryDraft(story) {
  const draft = {
    ...story,
    id: crypto.randomUUID(),
    createdAt: new Date().toISOString(),
    status: 'draft',
  }

  const drafts = getStoredDrafts()
  drafts.unshift(draft)
  saveStoredDrafts(drafts)

  return draft
}

export function getStoryDrafts() {
  return getStoredDrafts()
}

// Create and persist a storyline through the backend
export async function createStoryOnBackend(story) {
  const payload = {
    story_idea: story.storyline,
    creation_mode: story.creationMode || 'original',
    comic_id: story.comicId || null,
    chapter_count: Number(story.chapterCount || 1),
    genres: Array.isArray(story.genres)
      ? story.genres
      : story.genre
        ? [story.genre]
        : [],
    tone: story.tone || 'Balanced',
    language: story.language || 'English',
    content_mode: story.contentMode || 'general',
    additional_instructions: story.additionalInstructions || null,
  }

  const response = await api.post('/api/v1/stories/', payload)

  const savedStory = {
    ...story,
    backendId: response.data.id,
    backendStoryline: response.data.storyline,
    provider: response.data.provider,
    model: response.data.model,
    status: 'saved',
    updatedAt: new Date().toISOString(),
  }

  const drafts = getStoredDrafts()
  drafts.unshift(savedStory)
  saveStoredDrafts(drafts)

  return response.data
}

// Retrieve a saved storyline
export async function getStoryFromBackend(storylineId) {
  const response = await api.get(
    `/api/v1/stories/${storylineId}`
  )

  return response.data
}

// Update an existing backend storyline
export async function updateStoryOnBackend(storylineId, storyline) {
  const response = await api.put(
    `/api/v1/stories/${storylineId}`,
    storyline
  )

  return response.data
}

