import { useDropzone } from 'react-dropzone'
import { UploadCloud, FileText } from 'lucide-react'

export default function DropZone({ onFileSelect }) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'application/pdf': ['.pdf'],
    },
    maxFiles: 1,
    maxSize: 25 * 1024 * 1024,
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0])
      }
    },
  })

  return (
    <div
      {...getRootProps()}
      className={`cursor-pointer rounded-2xl border-2 border-dashed p-10 text-center transition ${
        isDragActive
          ? 'border-violet-400 bg-violet-500/10'
          : 'border-white/15 bg-white/3 hover:border-violet-400/60'
      }`}
    >
      <input {...getInputProps()} />

      <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-violet-500/15">
        {isDragActive ? (
          <FileText size={30} className="text-violet-400" />
        ) : (
          <UploadCloud size={30} className="text-violet-400" />
        )}
      </div>

      <h3 className="text-lg font-semibold text-white">
        {isDragActive ? 'Drop your comic here!' : 'Upload your comic PDF'}
      </h3>

      <p className="mt-2 text-sm text-gray-400">
        Drag and drop your PDF here, or click to browse
      </p>

      <p className="mt-4 text-xs text-gray-500">
        PDF only · Maximum file size: 25 MB
      </p>
    </div>
  )
}