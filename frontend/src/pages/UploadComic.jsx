
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, Sparkles, UploadCloud } from 'lucide-react'

import DropZone from '../components/upload/DropZone'
import FilePreview from '../components/upload/FilePreview'
import UploadProgress from '../components/upload/UploadProgress'
import { uploadComic } from '../services/uploadService'

export default function UploadComic() {
  const navigate = useNavigate()

  const [file, setFile] = useState(null)
  const [progress, setProgress] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [uploadedComic, setUploadedComic] = useState(null)

  const handleFileSelect = (selectedFile) => {
    setFile(selectedFile)
    setProgress(0)
    setError('')
    setUploadedComic(null)
  }

  const handleRemove = () => {
    setFile(null)
    setProgress(0)
    setError('')
    setUploadedComic(null)
  }

  const handleUpload = async () => {
    if (!file || loading) return

    setLoading(true)
    setError('')
    setProgress(0)

    try {
      const result = await uploadComic(file, setProgress)

setProgress(100)
setUploadedComic(result)

if (result.id) {
  sessionStorage.setItem('hoshikai_comic_id', result.id)
}
    } catch (err) {
  console.error('Comic upload error:', err)

  const detail = err.response?.data?.detail

  setError(
    typeof detail === 'string'
      ? detail
      : Array.isArray(detail)
        ? detail.map((item) => item.msg).join(', ')
        : err.response
          ? `Upload failed (${err.response.status}): ${JSON.stringify(err.response.data)}`
          : `Connection error: ${err.message}`
  )
} finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-8">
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
          Upload Your Comic
        </h1>

        <p className="mt-3 max-w-2xl text-sm leading-6 text-gray-400">
          Upload an existing manga or comic PDF. HOSHIKAI will use it
          as a reference for understanding your story and characters.
        </p>
      </div>

      <div className="space-y-5 rounded-2xl border border-white/10 bg-white/3 p-6">
        {!uploadedComic && (
          <>
            <DropZone onFileSelect={handleFileSelect} />

            {file && (
              <FilePreview file={file} onRemove={handleRemove} />
            )}
          </>
        )}

        {loading && <UploadProgress progress={progress} />}

        {error && (
          <p className="rounded-xl bg-red-500/10 p-3 text-sm text-red-400">
            {error}
          </p>
        )}

        {uploadedComic && (
          <div className="space-y-3 rounded-xl border border-green-500/20 bg-green-500/10 p-5">
            <p className="font-semibold text-green-400">
              Comic uploaded successfully!
            </p>

            {uploadedComic.id && (
              <p className="break-all text-sm text-gray-300">
                Comic ID: {uploadedComic.id}
              </p>
            )}

            <button
              onClick={handleRemove}
              className="text-sm text-violet-300 hover:text-violet-200"
            >
              Upload another comic
            </button>
          </div>
        )}

        {!uploadedComic && (
          <button
            onClick={handleUpload}
            disabled={!file || loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-40"
          >
            <UploadCloud size={18} />
            {loading ? 'Uploading...' : 'Upload Comic'}
          </button>
        )}
      </div>
    </div>
  )
}
