import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { PaginatedResponse } from '../../../core/models/api-response.model';
import { Project } from '../../../core/models/project.model';
import { ApiService } from '../../../core/services/api.service';
import { AuthService } from '../../../core/services/auth.service';
import { NotificationService } from '../../../core/services/notification.service';
import { EmptyStateComponent } from '../../../shared/components/empty-state/empty-state.component';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';


@Component({
  selector: 'app-project-list',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink, EmptyStateComponent, LoadingSpinnerComponent],
  templateUrl: './project-list.component.html',
  styleUrl: './project-list.component.scss',
})
export class ProjectListComponent {
  private readonly fb = inject(FormBuilder);
  private readonly api = inject(ApiService);
  private readonly auth = inject(AuthService);
  private readonly notifications = inject(NotificationService);

  readonly loading = signal(true);
  readonly savingProject = signal(false);
  readonly projects = signal<Project[]>([]);
  readonly currentUser = this.auth.currentUser();

  readonly projectForm = this.fb.nonNullable.group({
    name: ['', [Validators.required]],
    key: ['', [Validators.required, Validators.maxLength(10)]],
    description: [''],
  });

  constructor() {
    this.loadProjects();
  }

  canCreateProject(): boolean {
    return this.currentUser()?.role === 'admin';
  }

  createProject(): void {
    if (!this.canCreateProject() || this.projectForm.invalid || this.savingProject()) {
      this.projectForm.markAllAsTouched();
      return;
    }

    this.savingProject.set(true);
    const value = this.projectForm.getRawValue();
    this.api.post<Project>('/projects/', {
      name: value.name,
      key: value.key.toUpperCase(),
      description: value.description || null,
    }).subscribe({
      next: (project) => {
        this.projects.update((current) => [project, ...current]);
        this.projectForm.reset({ name: '', key: '', description: '' });
        this.notifications.success('Project created.');
      },
      error: () => this.notifications.error('Unable to create the project right now.'),
    }).add(() => this.savingProject.set(false));
  }

  trackByProject(_: number, project: Project): number {
    return project.id;
  }

  private loadProjects(): void {
    this.loading.set(true);
    this.api.get<PaginatedResponse<Project>>('/projects/', { page_size: 100 }).subscribe({
      next: (response) => this.projects.set(response.results),
      error: () => this.notifications.error('Unable to load projects right now.'),
    }).add(() => this.loading.set(false));
  }
}
