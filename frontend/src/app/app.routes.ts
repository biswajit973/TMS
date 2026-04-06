import { Routes } from '@angular/router';

import { authGuard } from './core/guards/auth.guard';
import { roleGuard } from './core/guards/role.guard';


export const routes: Routes = [
  {
    path: '',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./layouts/main-layout/main-layout.component').then((module) => module.MainLayoutComponent),
    children: [
      {
        path: '',
        pathMatch: 'full',
        redirectTo: 'dashboard',
      },
      {
        path: 'dashboard',
        loadComponent: () =>
          import('./features/dashboard/dashboard.component').then((module) => module.DashboardComponent),
      },
      {
        path: 'projects',
        loadComponent: () =>
          import('./features/projects/project-list/project-list.component').then(
            (module) => module.ProjectListComponent,
          ),
      },
      {
        path: 'help',
        loadComponent: () =>
          import('./features/help/help.component').then((module) => module.HelpComponent),
      },
      {
        path: 'projects/:id',
        loadComponent: () =>
          import('./features/projects/project-detail/project-detail.component').then(
            (module) => module.ProjectDetailComponent,
          ),
        children: [
          {
            path: '',
            pathMatch: 'full',
            redirectTo: 'board',
          },
          {
            path: 'board',
            loadComponent: () =>
              import('./features/board/board.component').then((module) => module.BoardComponent),
          },
          {
            path: 'tasks',
            loadComponent: () =>
              import('./features/tasks/task-list/task-list.component').then(
                (module) => module.TaskListComponent,
              ),
          },
          {
            path: 'settings',
            loadComponent: () =>
              import('./features/projects/project-detail/project-settings.component').then(
                (module) => module.ProjectSettingsComponent,
              ),
          },
        ],
      },
      {
        path: 'admin/users',
        canActivate: [roleGuard],
        data: { role: 'admin' },
        loadComponent: () =>
          import('./features/admin/user-management/user-management.component').then(
            (module) => module.UserManagementComponent,
          ),
      },
      {
        path: 'admin/activity',
        canActivate: [roleGuard],
        data: { role: 'admin' },
        loadComponent: () =>
          import('./features/admin/activity-feed/activity-feed.component').then(
            (module) => module.ActivityFeedComponent,
          ),
      },
    ],
  },
  {
    path: '',
    loadComponent: () =>
      import('./layouts/auth-layout/auth-layout.component').then((module) => module.AuthLayoutComponent),
    children: [
      {
        path: 'login',
        loadComponent: () =>
          import('./features/auth/login/login.component').then((module) => module.LoginComponent),
      },
      {
        path: 'register',
        loadComponent: () =>
          import('./features/auth/register/register.component').then((module) => module.RegisterComponent),
      },
    ],
  },
  {
    path: '**',
    redirectTo: 'dashboard',
  },
];
