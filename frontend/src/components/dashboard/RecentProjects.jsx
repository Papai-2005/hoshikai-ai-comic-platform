import { FolderOpen, Plus } from 'lucide-react'
import Card from '../ui/Card'
import Button from '../ui/Button'

export default function RecentProjects({ projects, onCreate }) {
  return (
    <section className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Recent Projects</h2>
          <p className="mt-1 text-sm text-gray-500">
            Continue where your creativity left off.
          </p>
        </div>

        <Button variant="secondary" onClick={onCreate}>
          <Plus size={16} className="mr-2 inline" />
          New Project
        </Button>
      </div>

      {projects.length === 0 ? (
        <Card className="flex min-h-48 flex-col items-center justify-center text-center">
          <div className="rounded-2xl bg-violet-500/10 p-4">
            <FolderOpen size={28} className="text-violet-400" />
          </div>

          <h3 className="mt-4 font-medium">No projects yet</h3>

          <p className="mt-2 max-w-sm text-sm text-gray-500">
            Your comic projects will appear here when you start creating.
          </p>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {projects.map((project) => (
            <Card key={project.id}>
              <h3 className="font-semibold">{project.title}</h3>
              <p className="mt-2 text-sm text-gray-400">
                {project.status}
              </p>
            </Card>
          ))}
        </div>
      )}
    </section>
  )
}