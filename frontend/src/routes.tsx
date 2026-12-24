/**
 * Links each address to its page.
 *
 * `App.tsx` gives this table to the router. The names in the menu are in `layout/menu.ts`:
 * to add a page, change both files.
 */

import { Navigate, type RouteObject } from 'react-router'

import { AppShell } from './layout/AppShell'
import { PATHS } from './layout/menu'
import { NotFoundPage } from './pages/problems/NotFoundPage'
import { PageProblem } from './pages/problems/PageProblem'
import { Skeleton } from './ui/Skeleton'

// The address of the overview in the previous version of the app.
const OLD_OVERVIEW_PATH = '/vue-ensemble'

/** Every address of the app. The code of a page is only loaded when somebody opens it. */
export const routes: RouteObject[] = [
  {
    element: <AppShell />,
    children: [
      page(PATHS.overview, () =>
        import('./pages/overview/OverviewPage').then((file) => file.OverviewPage),
      ),
      page(PATHS.publications, () =>
        import('./pages/publications/PublicationsPage').then((file) => file.PublicationsPage),
      ),
      page(PATHS.weakSignals, () =>
        import('./pages/weak-signals/WeakSignalsPage').then((file) => file.WeakSignalsPage),
      ),
      page(PATHS.sources, () =>
        import('./pages/sources/SourcesPage').then((file) => file.SourcesPage),
      ),
      page(PATHS.replyNetwork, () =>
        import('./pages/reply-network/ReplyNetworkPage').then((file) => file.ReplyNetworkPage),
      ),
      page(PATHS.alerts, () =>
        import('./pages/alerts/AlertsPage').then((file) => file.AlertsPage),
      ),
      page(PATHS.brief, () => import('./pages/brief/BriefPage').then((file) => file.BriefPage)),
      page(PATHS.memory, () =>
        import('./pages/memory/MemoryPage').then((file) => file.MemoryPage),
      ),
      page(PATHS.course, () =>
        import('./pages/course/CoursePage').then((file) => file.CoursePage),
      ),
      { path: OLD_OVERVIEW_PATH, element: <Navigate to={PATHS.overview} replace /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]

/** Describe one page: its address, how to load it, and what to show if that fails. */
function page(path: string, loadPage: () => Promise<() => React.ReactNode>): RouteObject {
  return {
    path,
    lazy: async () => ({ Component: await loadPage() }),
    // Only seen when the app opens, while the code of the first page is loading.
    hydrateFallbackElement: <Skeleton className="h-10 w-72" />,
    errorElement: <PageProblem />,
  }
}
