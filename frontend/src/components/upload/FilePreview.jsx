import { FileText, X, CheckCircle2 } from 'lucide-react'

export default function FilePreview({ file, onRemove }) {
  if (!file) return null

  return (
    <div className="flex items-center gap-4 rounded-xl border border-white/10 bg-white/4 p-4">
      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-violet-500/15">
        <FileText className="text-violet-400" size={24} />
      </div>

      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-white">
          {file.name}
        </p>
        <p className="mt-1 text-xs text-gray-400">
          {(file.size / (1024 * 1024)).toFixed(2)} MB · PDF
        </p>
      </div>

      <CheckCircle2 size={20} className="shrink-0 text-green-400" />

      <button
        type="button"
        onClick={onRemove}
        className="rounded-lg p-2 text-gray-400 hover:bg-white/10 hover:text-white"
        aria-label="Remove selected file"
      >
        <X size={18} />
      </button>
    </div>
  )
}