
import axios from 'axios'

const STORY_STORAGE_KEY = 'hoshikai_story_drafts'
const CHAPTER_STORAGE_KEY = 'hoshikai_chapter_requests'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// -----------------------------
// LOCAL STORAGE
// -----------------------------

export function getSavedStories() {
  try {
    const stories = JSON.parse(
      localStorage.getItem(STORY_STORAGE_KEY) || '[]'
    )

    return Array.isArray(stories) ? stories : []
  } catch {
    return []
  }
}

export function getChapterRequests() {
  try {
    const requests = JSON.parse(
      localStorage.getItem(CHAPTER_STORAGE_KEY) || '[]'
    )

    return Array.isArray(requests) ? requests : []
  } catch {
    return []
  }
}

function storeChapterRequests(requests) {
  localStorage.setItem(
    CHAPTER_STORAGE_KEY,
    JSON.stringify(requests)
  )
}

export function saveChapterRequest(chapter) {
  const requests = getChapterRequests()

  const newRequest = {
    ...chapter,
    id: crypto.randomUUID(),
    createdAt: new Date().toISOString(),
    status: 'pending',
  }

  requests.unshift(newRequest)
  storeChapterRequests(requests)

  return newRequest
}

// -----------------------------
// BACKEND CHAPTER PLANNING
// -----------------------------

export async function createChapterPlan({
  storylineId,
  storyline,
  chapterCount = 1,
  language = 'English',
  additionalInstructions = null,
}) {
  if (!storylineId) {
    throw new Error('A saved backend storyline ID is required.')
  }

  if (!storyline) {
    throw new Error('Storyline data is required.')
  }

  const payload = {
    storyline,
    chapter_count: Number(chapterCount),
    language,
    additional_instructions: additionalInstructions || null,
  }

  const response = await api.post(
    `/api/v1/stories/${storylineId}/chapters`,
    payload
  )

  return response.data
}

// -----------------------------
// RETRIEVE GENERATED CHAPTERS
// -----------------------------

export async function getGeneratedChapters(storylineId) {
  if (!storylineId) {
    throw new Error('A storyline ID is required.')
  }

  const response = await api.get(
    `/api/v1/generated-chapters/storyline/${storylineId}`
  )

  return response.data
}

export async function getGeneratedChapter(chapterId) {
  if (!chapterId) {
    throw new Error('A chapter ID is required.')
  }

  const response = await api.get(
    `/api/v1/generated-chapters/${chapterId}`
  )

  return response.data
}

// -----------------------------
// PERSIST GENERATED CHAPTER
// -----------------------------

export async function persistGeneratedChapter({
  storylineId,
  chapterNumber,
  totalPages = 0,
  chapterPlanId = null,
  pages = [],
  pdfPath = null,
  metadata = {},
}) {
  if (!storylineId) {
    throw new Error('A saved storyline ID is required.')
  }

  const payload = {
    storyline_id: storylineId,
    chapter_number: Number(chapterNumber),
    total_pages: Number(totalPages),
    chapter_plan_id: chapterPlanId,
    pages,
    pdf_path: pdfPath,
    metadata,
  }

  const response = await api.post(
    '/api/v1/generated-chapters/',
    payload
  )

  return response.data
}

// -----------------------------
// UPDATE LOCAL REQUEST STATUS
// -----------------------------

export function updateChapterRequest(requestId, updates) {
  const requests = getChapterRequests()

  const updatedRequests = requests.map((request) =>
    request.id === requestId
      ? { ...request, ...updates, updatedAt: new Date().toISOString() }
      : request
  )

  storeChapterRequests(updatedRequests)

  return updatedRequests.find(
    (request) => request.id === requestId
  )
}

