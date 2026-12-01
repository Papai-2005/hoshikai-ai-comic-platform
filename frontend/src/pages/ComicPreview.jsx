
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { FileText, Sparkles, Download, Database } from 'lucide-react'

import { downloadChapterPdf } from '../services/pdfService'
import { getChapterRequests } from '../services/chapterService'

import PreviewHeader from '../components/preview/PreviewHeader'
import PageNavigator from '../components/preview/PageNavigator'
import MangaPage from '../components/preview/MangaPage'

function getActivePlan() {
  try {
    return JSON.parse(
      localStorage.getItem('hoshikai_active_chapter_plan') || 'null'
    )
  } catch {
    return null
  }
}

export default function ComicPreview() {
  const navigate = useNavigate()

  const [requests] = useState(() => getChapterRequests())
  const [activePlan] = useState(() => getActivePlan())

  const initialRequestId =
    activePlan?.localRequestId || requests[0]?.id || ''

  const [selectedId, setSelectedId] = useState(initialRequestId)
  const [currentPage, setCurrentPage] = useState(1)
  const [pdfError, setPdfError] = useState('')

  const selectedRequest = useMemo(() => {
    const request = requests.find(
      (item) => item.id === selectedId
    )

    if (!request) return null

    if (
      activePlan &&
      activePlan.localRequestId === request.id
    ) {
      return {
        ...request,
        backendChapterPlan: activePlan.chapter_plan,
        backendStoryId: activePlan.storyId,
        status: 'planned',
      }
    }

    return request
  }, [requests, selectedId, activePlan])

  const totalPages = useMemo(() => {
    if (!selectedRequest) return 1

    const pageCounts = {
      short: 10,
      medium: 16,
      long: 26,
    }

    return pageCounts[selectedRequest.length] || 16
  }, [selectedRequest])

  const handleSelect = (id) => {
    setSelectedId(id)
    setCurrentPage(1)
    setPdfError('')
  }

  const handleDownloadPdf = () => {
    if (!selectedRequest) return

    try {
      setPdfError('')
      downloadChapterPdf(selectedRequest)
    } catch (error) {
      setPdfError(
        error.message || 'Unable to generate PDF.'
      )
    }
  }

  const hasBackendPlan = Boolean(
    selectedRequest?.backendChapterPlan
  )

  return (
    <div className="min-h-screen bg-[#111326] px-4 py-8 text-white sm:px-6 lg:px-10">
      <div className="mx-auto max-w-6xl">

        {selectedRequest ? (
          <>
            <PreviewHeader
              request={selectedRequest}
              onBack={() => navigate('/chapter')}
            />

            {requests.length > 1 && (
              <div className="mb-6">
                <label className="mb-2 block text-sm text-gray-400">
                  Select chapter request
                </label>

                <select
                  value={selectedId}
                  onChange={(event) => handleSelect(event.target.value)}
                  className="w-full rounded-xl border border-white/10 bg-[#191B33] px-4 py-3 text-sm text-white outline-none focus:border-violet-500"
                >
                  {requests.map((request) => (
                    <option
                      key={request.id}
                      value={request.id}
                      className="bg-[#191B33]"
                    >
                      {request.storyTitle} — Chapter {request.chapterNumber}: {request.chapterTitle}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className="mb-6 grid gap-4 lg:grid-cols-[1fr_2fr]">
              <div className="rounded-2xl border border-white/10 bg-[#191B33] p-5">
                <h2 className="mb-4 font-semibold">
                  Chapter Information
                </h2>

                <div className="space-y-4 text-sm">
                  <div>
                    <p className="text-gray-500">Story</p>
                    <p className="mt-1 text-gray-200">
                      {selectedRequest.storyTitle}
                    </p>
                  </div>

                  <div>
                    <p className="text-gray-500">Chapter</p>
                    <p className="mt-1 text-gray-200">
                      {selectedRequest.chapterNumber} — {selectedRequest.chapterTitle}
                    </p>
                  </div>

                  <div>
                    <p className="text-gray-500">Planned length</p>
                    <p className="mt-1 capitalize text-gray-200">
                      {selectedRequest.length}
                    </p>
                  </div>

                  <div>
                    <p className="text-gray-500">Generation status</p>

                    <span className={`mt-1 inline-block rounded-full px-3 py-1 text-xs ${
                      hasBackendPlan
                        ? 'bg-green-400/10 text-green-300'
                        : 'bg-amber-400/10 text-amber-300'
                    }`}>
                      {hasBackendPlan
                        ? 'Backend chapter plan generated'
                        : 'Local preview — no backend plan'}
                    </span>
                  </div>
                </div>
              </div>

              <div className="rounded-2xl border border-violet-400/20 bg-violet-500/5 p-5">
                <div className="mb-3 flex items-center gap-2 text-violet-300">
                  <Sparkles size={18} />
                  <h2 className="font-semibold">
                    Chapter Instructions
                  </h2>
                </div>

                <p className="whitespace-pre-wrap text-sm leading-7 text-gray-300">
                  {selectedRequest.instructions || 'No instructions provided.'}
                </p>

                {selectedRequest.keyEvents && (
                  <div className="mt-4 border-t border-white/10 pt-4">
                    <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-gray-400">
                      Important events
                    </p>

                    <p className="whitespace-pre-wrap text-sm text-gray-300">
                      {selectedRequest.keyEvents}
                    </p>
                  </div>
                )}
              </div>
            </div>

            {hasBackendPlan && (
              <div className="mb-6 rounded-2xl border border-green-400/20 bg-green-400/5 p-5">
                <div className="flex items-center gap-2 text-green-300">
                  <Database size={18} />
                  <h2 className="font-semibold">
                    Backend Chapter Plan
                  </h2>
                </div>

                <p className="mt-2 text-sm text-gray-300">
                  Your chapter plan was generated and saved by the backend.
                  The current manga panels remain layout placeholders until
                  the comic-rendering workflow is connected.
                </p>

                <p className="mt-2 text-xs text-gray-500">
                  Provider: {activePlan?.provider || selectedRequest.provider || 'Configured provider'}
                </p>
              </div>
            )}

            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="font-semibold">
                  Manga Page Preview
                </h2>

                <p className="mt-1 text-xs text-gray-500">
                  Layout demonstration — actual comic artwork has not been rendered.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <span className="rounded-lg bg-white/5 px-3 py-2 text-xs text-gray-300">
                  {totalPages} planned pages
                </span>

                <button
                  type="button"
                  onClick={handleDownloadPdf}
                  className="flex items-center gap-2 rounded-xl bg-violet-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-violet-500"
                >
                  <Download size={17} />
                  Download PDF
                </button>
              </div>
            </div>

            {pdfError && (
              <div className="mb-4 rounded-xl border border-red-400/20 bg-red-400/10 p-3 text-sm text-red-300">
                {pdfError}
              </div>
            )}

            <div className="space-y-4">
              <PageNavigator
                currentPage={currentPage}
                totalPages={totalPages}
                onPrevious={() =>
                  setCurrentPage((page) => Math.max(1, page - 1))
                }
                onNext={() =>
                  setCurrentPage((page) => Math.min(totalPages, page + 1))
                }
              />

              <MangaPage
                request={selectedRequest}
                pageNumber={currentPage}
              />

              <PageNavigator
                currentPage={currentPage}
                totalPages={totalPages}
                onPrevious={() =>
                  setCurrentPage((page) => Math.max(1, page - 1))
                }
                onNext={() =>
                  setCurrentPage((page) => Math.min(totalPages, page + 1))
                }
              />
            </div>
          </>
        ) : (
          <div className="py-20 text-center">
            <FileText
              size={42}
              className="mx-auto mb-4 text-violet-400"
            />

            <h1 className="text-2xl font-bold">
              No Chapter Requests Found
            </h1>

            <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-gray-400">
              Generate a chapter plan first. Once available, you can
              inspect its details and preview the manga layout here.
            </p>

            <button
              type="button"
              onClick={() => navigate('/chapter')}
              className="mt-6 rounded-xl bg-violet-600 px-6 py-3 text-sm font-semibold hover:bg-violet-500"
            >
              Go to Chapter Generation
            </button>
          </div>
        )}

      </div>
    </div>
  )
}

