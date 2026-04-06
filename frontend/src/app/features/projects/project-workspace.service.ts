import { Injectable, inject, signal } from '@angular/core';

import { Project } from '../../core/models/project.model';
import { ApiService } from '../../core/services/api.service';
import { NotificationService } from '../../core/services/notification.service';


@Injectable({ providedIn: 'root' })
export class ProjectWorkspaceService {
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);

  private readonly projectState = signal<Project | null>(null);
  readonly project = this.projectState.asReadonly();
  readonly loading = signal(false);

  loadProject(projectId: number): void {
    this.loading.set(true);
    this.api.get<Project>(`/projects/${projectId}/`).subscribe({
      next: (project) => this.projectState.set(project),
      error: () => this.notifications.error('Unable to load the selected project.'),
    }).add(() => this.loading.set(false));
  }

  setProject(project: Project | null): void {
    this.projectState.set(project);
  }
}
