import { CommonModule } from '@angular/common';
import { Component, effect, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';

import { PaginatedResponse } from '../../../core/models/api-response.model';
import { Project } from '../../../core/models/project.model';
import { Label, Sprint, SPRINT_STATUSES } from '../../../core/models/task.model';
import { ApiService } from '../../../core/services/api.service';
import { AuthService } from '../../../core/services/auth.service';
import { NotificationService } from '../../../core/services/notification.service';
import { ConfirmDialogComponent } from '../../../shared/components/confirm-dialog/confirm-dialog.component';
import { EmptyStateComponent } from '../../../shared/components/empty-state/empty-state.component';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';
import { ProjectWorkspaceService } from '../project-workspace.service';


@Component({
  selector: 'app-project-settings',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, ConfirmDialogComponent, EmptyStateComponent, LoadingSpinnerComponent],
  templateUrl: './project-settings.component.html',
  styleUrl: './project-settings.component.scss',
})
export class ProjectSettingsComponent {
  private readonly fb = inject(FormBuilder);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly api = inject(ApiService);
  private readonly auth = inject(AuthService);
  private readonly notifications = inject(NotificationService);
  private readonly workspace = inject(ProjectWorkspaceService);

  readonly projectId = Number(this.route.parent?.snapshot.paramMap.get('id'));
  readonly project = this.workspace.project;
  readonly currentUser = this.auth.currentUser();

  readonly labelsLoading = signal(true);
  readonly sprintsLoading = signal(true);
  readonly savingProject = signal(false);
  readonly savingLabel = signal(false);
  readonly savingSprint = signal(false);
  readonly deletingProject = signal(false);
  readonly deletingLabelIds = signal<number[]>([]);
  readonly deletingSprintIds = signal<number[]>([]);
  readonly editingSprintId = signal<number | null>(null);
  
  readonly labelToDelete = signal<Label | null>(null);
  readonly sprintToDelete = signal<Sprint | null>(null);
  readonly showDeleteProjectConfirm = signal(false);
  readonly labels = signal<Label[]>([]);
  readonly sprints = signal<Sprint[]>([]);
  readonly sprintStatuses = SPRINT_STATUSES;

  readonly projectForm = this.fb.nonNullable.group({
    name: ['', [Validators.required]],
    key: ['', [Validators.required, Validators.maxLength(10)]],
    description: [''],
  });

  readonly labelForm = this.fb.nonNullable.group({
    name: ['', [Validators.required]],
    color: ['#2563EB', [Validators.required]],
  });

  readonly sprintForm = this.fb.nonNullable.group({
    name: ['', [Validators.required]],
    goal: [''],
    start_date: [''],
    end_date: [''],
    status: ['planned' as Sprint['status']],
  });

  constructor() {
    this.workspace.loadProject(this.projectId);
    this.loadLabels();
    this.loadSprints();

    effect(() => {
      const project = this.project();
      if (!project) {
        return;
      }
      this.projectForm.patchValue(
        {
          name: project.name,
          key: project.key,
          description: project.description ?? '',
        },
        { emitEvent: false },
      );
    });

    effect(() => {
      if (this.canEditProject()) {
        this.projectForm.enable({ emitEvent: false });
      } else {
        this.projectForm.disable({ emitEvent: false });
      }

      if (this.canManageLabels()) {
        this.labelForm.enable({ emitEvent: false });
      } else {
        this.labelForm.disable({ emitEvent: false });
      }

      if (this.canManageSprints()) {
        this.sprintForm.enable({ emitEvent: false });
      } else {
        this.sprintForm.disable({ emitEvent: false });
      }
    });
  }

  canEditProject(): boolean {
    const user = this.currentUser();
    const project = this.project();
    return Boolean(user && project && (user.role === 'admin' || user.id === project.owner.id));
  }

  canManageLabels(): boolean {
    return this.currentUser()?.role === 'admin';
  }

  canManageSprints(): boolean {
    return this.canEditProject();
  }

  canDeleteProject(): boolean {
    return this.currentUser()?.role === 'admin';
  }

  saveProject(): void {
    if (!this.canEditProject() || this.projectForm.invalid || this.savingProject()) {
      this.projectForm.markAllAsTouched();
      return;
    }

    this.savingProject.set(true);
    const value = this.projectForm.getRawValue();
    this.api
      .patch<Project>(`/projects/${this.projectId}/`, {
        name: value.name,
        key: value.key.toUpperCase(),
        description: value.description || null,
      })
      .subscribe({
        next: (project) => {
          this.workspace.setProject(project);
          this.notifications.success('Project updated.');
        },
        error: () => this.notifications.error('Unable to update the project right now.'),
      })
      .add(() => this.savingProject.set(false));
  }

  createLabel(): void {
    if (!this.canManageLabels() || this.labelForm.invalid || this.savingLabel()) {
      this.labelForm.markAllAsTouched();
      return;
    }

    this.savingLabel.set(true);
    const value = this.labelForm.getRawValue();
    this.api
      .post<Label>(`/projects/${this.projectId}/labels/`, {
        name: value.name,
        color: value.color,
      })
      .subscribe({
        next: (label) => {
          this.labels.update((current) => [...current, label].sort((a, b) => a.name.localeCompare(b.name)));
          this.labelForm.reset({ name: '', color: '#2563EB' });
          this.notifications.success('Label created.');
        },
        error: () => this.notifications.error('Unable to create the label right now.'),
      })
      .add(() => this.savingLabel.set(false));
  }

  deleteLabel(label: Label): void {
    if (!this.canManageLabels()) {
      return;
    }
    this.labelToDelete.set(label);
  }

  confirmDeleteLabel(confirmed: boolean): void {
    const label = this.labelToDelete();
    this.labelToDelete.set(null);

    if (!confirmed || !label) {
      return;
    }

    this.deletingLabelIds.update((current) => [...current, label.id]);
    this.api.delete(`/labels/${label.id}/`).subscribe({
      next: () => {
        this.labels.update((current) => current.filter((item) => item.id !== label.id));
        this.notifications.success('Label deleted.');
      },
      error: () => this.notifications.error('Unable to delete the label right now.'),
    }).add(() => this.deletingLabelIds.update((current) => current.filter((id) => id !== label.id)));
  }

  isDeletingLabel(labelId: number): boolean {
    return this.deletingLabelIds().includes(labelId);
  }

  trackByLabel(_: number, label: Label): number {
    return label.id;
  }

  saveSprint(): void {
    if (!this.canManageSprints() || this.sprintForm.invalid || this.savingSprint()) {
      this.sprintForm.markAllAsTouched();
      return;
    }

    this.savingSprint.set(true);
    const value = this.sprintForm.getRawValue();
    const payload = {
      name: value.name,
      goal: value.goal || null,
      start_date: value.start_date || null,
      end_date: value.end_date || null,
      status: value.status,
    };
    const sprintId = this.editingSprintId();
    const request = sprintId
      ? this.api.patch<Sprint>(`/sprints/${sprintId}/`, payload)
      : this.api.post<Sprint>(`/projects/${this.projectId}/sprints/`, payload);

    request.subscribe({
      next: (sprint) => {
        this.sprints.update((current) => {
          const nextItems = sprintId
            ? current.map((item) => (item.id === sprint.id ? sprint : item))
            : [...current, sprint];
          return nextItems.sort((a, b) => a.name.localeCompare(b.name));
        });
        this.resetSprintForm();
        this.notifications.success(sprintId ? 'Sprint updated.' : 'Sprint created.');
      },
      error: () =>
        this.notifications.error(sprintId ? 'Unable to update the sprint right now.' : 'Unable to create the sprint right now.'),
    }).add(() => this.savingSprint.set(false));
  }

  startEditSprint(sprint: Sprint): void {
    if (!this.canManageSprints()) {
      return;
    }

    this.editingSprintId.set(sprint.id);
    this.sprintForm.reset({
      name: sprint.name,
      goal: sprint.goal ?? '',
      start_date: sprint.start_date ?? '',
      end_date: sprint.end_date ?? '',
      status: sprint.status,
    });
  }

  cancelSprintEdit(): void {
    this.resetSprintForm();
  }

  deleteSprint(sprint: Sprint): void {
    if (!this.canManageSprints()) {
      return;
    }
    this.sprintToDelete.set(sprint);
  }

  confirmDeleteSprint(confirmed: boolean): void {
    const sprint = this.sprintToDelete();
    this.sprintToDelete.set(null);

    if (!confirmed || !sprint) {
      return;
    }

    this.deletingSprintIds.update((current) => [...current, sprint.id]);
    this.api.delete(`/sprints/${sprint.id}/`).subscribe({
      next: () => {
        this.sprints.update((current) => current.filter((item) => item.id !== sprint.id));
        this.notifications.success('Sprint deleted.');
      },
      error: () => this.notifications.error('Unable to delete the sprint right now.'),
    }).add(() => this.deletingSprintIds.update((current) => current.filter((id) => id !== sprint.id)));
  }

  isDeletingSprint(sprintId: number): boolean {
    return this.deletingSprintIds().includes(sprintId);
  }

  trackBySprint(_: number, sprint: Sprint): number {
    return sprint.id;
  }

  deleteProject(): void {
    const project = this.project();
    if (!project || !this.canDeleteProject() || this.deletingProject()) {
      return;
    }
    this.showDeleteProjectConfirm.set(true);
  }

  confirmDeleteProject(confirmed: boolean): void {
    this.showDeleteProjectConfirm.set(false);
    const project = this.project();

    if (!confirmed || !project) {
      return;
    }

    this.deletingProject.set(true);
    this.api.delete(`/projects/${project.id}/`).subscribe({
      next: () => {
        this.workspace.setProject(null);
        this.notifications.success('Project deleted.');
        void this.router.navigateByUrl('/projects');
      },
      error: () => this.notifications.error('Unable to delete the project right now.'),
    }).add(() => this.deletingProject.set(false));
  }

  private loadLabels(): void {
    this.labelsLoading.set(true);
    this.api.get<PaginatedResponse<Label>>(`/projects/${this.projectId}/labels/`, { page_size: 100 }).subscribe({
      next: (response) =>
        this.labels.set([...response.results].sort((a, b) => a.name.localeCompare(b.name))),
      error: () => this.notifications.error('Unable to load project labels right now.'),
    }).add(() => this.labelsLoading.set(false));
  }

  private loadSprints(): void {
    this.sprintsLoading.set(true);
    this.api.get<PaginatedResponse<Sprint>>(`/projects/${this.projectId}/sprints/`, { page_size: 100 }).subscribe({
      next: (response) =>
        this.sprints.set([...response.results].sort((a, b) => a.name.localeCompare(b.name))),
      error: () => this.notifications.error('Unable to load project sprints right now.'),
    }).add(() => this.sprintsLoading.set(false));
  }

  private resetSprintForm(): void {
    this.editingSprintId.set(null);
    this.sprintForm.reset({
      name: '',
      goal: '',
      start_date: '',
      end_date: '',
      status: 'planned',
    });
  }
}
