import { useNavigate } from 'react-router-dom'

import WelcomeSection from '../components/dashboard/WelcomeSection'
import StatsGrid from '../components/dashboard/StatsGrid'
import RecentProjects from '../components/dashboard/RecentProjects'
import RecentChapters from '../components/dashboard/RecentChapters'
import QuickActions from '../components/dashboard/QuickActions'

import {
  dashboardStats,
  recentProjects,
  recentChapters,
} from '../utils/dashboardData'

export default function Dashboard() {
  const navigate = useNavigate()

  const handleAction = (action) => {
    const routes = {
      upload: '/upload',
      story: '/story',
      library: '/library',
    }

    navigate(routes[action])
  }

  return (
    <div className="space-y-9">
      <WelcomeSection onCreate={() => navigate('/story')} />

      <StatsGrid stats={dashboardStats} />

      <QuickActions onAction={handleAction} />

      <RecentProjects
        projects={recentProjects}
        onCreate={() => navigate('/story')}
      />

      <RecentChapters chapters={recentChapters} />
    </div>
  )
}