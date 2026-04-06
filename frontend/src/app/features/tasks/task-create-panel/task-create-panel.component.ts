import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnChanges, Output, SimpleChanges, inject, signal } from '@angular/core';
import { forkJoin } from 'rxjs';

import { PaginatedResponse } from '../../../core/models/api-response.model';
import { Label, Sprint, Task, TaskUpsertPayload } from '../../../core/models/task.model';
import { User } from '../../../core/models/user.model';
import { ApiService } from '../../../core/services/api.service';
import { NotificationService } from '../../../core/services/notification.service';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';
import { TaskFormComponent } from '../task-form/task-form.component';


@Component({
  selector: 'app-task-create-panel',
  standalone: true,
  imports: [CommonModule, LoadingSpinnerComponent, TaskFormComponent],
  templateUrl: './task-create-panel.component.html',
  styleUrl: './task-create-panel.component.scss',
})
export class TaskCreatePanelComponent implements OnChanges {
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);

  @Input({ required: true }) projectId!: number;
  @Output() closed = new EventEmitter<void>();
  @Output() created = new EventEmitter<Task>();

  readonly loading = signal(false);
  readonly saving = signal(false);
  readonly availableLabels = signal<Label[]>([]);
  readonly availableAssignees = signal<User[]>([]);
  readonly availableSprints = signal<Sprint[]>([]);

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['projectId']?.currentValue) {
      this.loadOptions();
    }
  }

  createTask(payload: TaskUpsertPayload): void {
    if (this.saving()) {
      return;
    }

    this.saving.set(true);
    this.api.post<Task>(`/projects/${this.projectId}/tasks/`, payload).subscribe({
      next: (task) => {
        this.notifications.success('Task created.');
        this.created.emit(task);
      },
      error: () => this.notifications.error('Unable to create the task right now.'),
    }).add(() => this.saving.set(false));
  }

  private loadOptions(): void {
    this.loading.set(true);
    forkJoin({
      labels: this.api.get<PaginatedResponse<Label>>(`/projects/${this.projectId}/labels/`, { page_size: 100 }),
      sprints: this.api.get<PaginatedResponse<Sprint>>(`/projects/${this.projectId}/sprints/`, { page_size: 100 }),
      users: this.api.get<PaginatedResponse<User>>('/auth/users/', { page_size: 100 }),
    }).subscribe({
      next: ({ labels, sprints, users }) => {
        this.availableLabels.set(labels.results);
        this.availableSprints.set(sprints.results);
        this.availableAssignees.set(users.results);
      },
      error: () => this.notifications.error('Unable to load task creation options right now.'),
    }).add(() => this.loading.set(false));
  }
}
