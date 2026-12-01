import {
  BrowserRouter,
  Routes,
  Route,
  useLocation,
  useNavigate,
} from 'react-router-dom'

import AppLayout from './components/layout/AppLayout'
import Dashboard from './pages/Dashboard'
import CreateStory from './pages/CreateStory'
import UploadComic from './pages/UploadComic'
import GenerateChapter from './pages/GenerateChapter';
import ComicPreview from './pages/ComicPreview';

function PlaceholderPage() {
  const location = useLocation()
  const navigate = useNavigate()

  const titles = {
    '/upload': 'Upload Comic',
    '/story': 'Create Story',
    '/library': 'My Library',
  }

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <h1 className="text-3xl font-bold">
        {titles[location.pathname] || 'HOSHIKAI'}
      </h1>

      <p className="mt-3 text-sm text-gray-400">
        This feature will be implemented in the upcoming development steps.
      </p>

      <button
        onClick={() => navigate('/')}
        className="mt-6 rounded-xl bg-violet-600 px-5 py-3 text-sm font-medium hover:bg-violet-500"
      >
        Back to Dashboard
      </button>
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <AppLayout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<UploadComic />} />
          <Route path="/story" element={<CreateStory />} />
          <Route path="/chapter" element={<GenerateChapter />} />
          <Route path="/preview" element={<ComicPreview />} />
        </Routes>
      </AppLayout>
    </BrowserRouter>
  )
}

export default App
