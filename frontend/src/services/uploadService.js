import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL

export async function uploadComic(file, onProgress) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await axios.post(
    `${API_BASE_URL}/api/v1/comics/`,
    formData,
    {
      onUploadProgress: (event) => {
        if (event.total) {
          const progress = Math.round(
            (event.loaded * 100) / event.total
          )
          onProgress(progress)
        }
      },
    }
  )

  return response.data
}
