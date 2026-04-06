import { CommonModule } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { FormsModule } from '@angular/forms';

import { PaginatedResponse } from '../../../core/models/api-response.model';
import { Sprint, TASK_PRIORITIES, TASK_STATUSES, Task } from '../../../core/models/task.model';
import { User } from '../../../core/models/user.model';
import { ApiService } from '../../../core/services/api.service';
import { NotificationService } from '../../../core/services/notification.service';
import { AvatarComponent } from '../../../shared/components/avatar/avatar.component';
import { EmptyStateComponent } from '../../../shared/components/empty-state/empty-state.component';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';
import { PriorityIconComponent } from '../../../shared/components/priority-icon/priority-icon.component';
import { SearchInputComponent } from '../../../shared/components/search-input/search-input.component';
import { StatusBadgeComponent } from '../../../shared/components/status-badge/status-badge.component';
import { TaskCreatePanelComponent } from '../task-create-panel/task-create-panel.component';
import { TaskDetailComponent } from '../task-detail/task-detail.component';

type TaskListSortField = 'title' | 'status' | 'priority' | 'assignee__username' | 'due_date' | 'created_at';
type SortDirection = 'asc' | 'desc';


@Component({
  selector: 'app-task-list',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    AvatarComponent,
    EmptyStateComponent,
    LoadingSpinnerComponent,
    PriorityIconComponent,
    SearchInputComponent,
    StatusBadgeComponent,
    TaskCreatePanelComponent,
    TaskDetailComponent,
  ],
  templateUrl: './task-list.component.html',
  styleUrl: './task-list.component.scss',
})
export class TaskListComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);
  private readonly pageSize = 20;

  readonly projectId = Number(this.route.parent?.snapshot.paramMap.get('id'));
  readonly loading = signal(true);
  readonly createPanelOpen = signal(false);
  readonly tasks = signal<Task[]>([]);
  readonly assignees = signal<User[]>([]);
  readonly sprints = signal<Sprint[]>([]);
  readonly selectedTask = signal<Task | null>(null);
  readonly page = signal(1);
  readonly count = signal(0);
  readonly statusFilter = signal('');
  readonly priorityFilter = signal('');
  readonly assigneeFilter = signal('');
  readonly sprintFilter = signal('');
  readonly searchTerm = signal('');
  readonly sortField = signal<TaskListSortField>('created_at');
  readonly sortDirection = signal<SortDirection>('desc');
  readonly statuses = TASK_STATUSES;
  readonly priorities = TASK_PRIORITIES;
  readonly totalPages = computed(() => Math.max(1, Math.ceil(this.count() / this.pageSize)));
  readonly pageSummary = computed(() => {
    const total = this.count();
    if (!total) {
      return 'No tasks found';
    }

    const start = (this.page() - 1) * this.pageSize + 1;
    const end = Math.min(this.page() * this.pageSize, total);
    return `Showing ${start}-${end} of ${total} tasks`;
  });

  constructor() {
    this.loadAssignees();
    this.loadSprints();
    this.loadTasks();
  }

  updateSearch(term: string): void {
    this.searchTerm.set(term);
    this.page.set(1);
    this.loadTasks();
  }

  openTask(task: Task): void {
    this.selectedTask.set(task);
  }

  handleTaskUpdated(task: Task): void {
    this.selectedTask.set(task);
    this.loadTasks();
  }

  openCreatePanel(): void {
    this.createPanelOpen.set(true);
  }

  closeCreatePanel(): void {
    this.createPanelOpen.set(false);
  }

  handleTaskCreated(task: Task): void {
    this.createPanelOpen.set(false);
    this.selectedTask.set(task);
    this.loadTasks();
  }

  applyFilters(): void {
    this.page.set(1);
    this.loadTasks();
  }

  updateAssigneeFilter(value: string): void {
    this.assigneeFilter.set(value);
    this.applyFilters();
  }

  updateSprintFilter(value: string): void {
    this.sprintFilter.set(value);
    this.applyFilters();
  }

  toggleSort(field: TaskListSortField): void {
    if (this.sortField() === field) {
      this.sortDirection.set(this.sortDirection() === 'asc' ? 'desc' : 'asc');
    } else {
      this.sortField.set(field);
      this.sortDirection.set(field === 'created_at' || field === 'due_date' ? 'desc' : 'asc');
    }

    this.page.set(1);
    this.loadTasks();
  }

  nextPage(): void {
    if (this.page() >= this.totalPages()) {
      return;
    }
    this.page.update((current) => current + 1);
    this.loadTasks();
  }

  previousPage(): void {
    this.page.update((current) => Math.max(1, current - 1));
    this.loadTasks();
  }

  closeTaskDetail(): void {
    this.selectedTask.set(null);
  }

  formatLabel(value: string): string {
    return value
      .split('_')
      .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
      .join(' ');
  }

  assigneeLabel(user: User | null | undefined): string {
    if (!user) {
      return 'Unassigned';
    }

    return [user.first_name, user.last_name].filter(Boolean).join(' ').trim() || user.username;
  }

  sprintLabel(task: Task): string {
    return task.sprint?.name ?? 'Backlog';
  }

  sortSymbol(field: TaskListSortField): string {
    if (this.sortField() !== field) {
      return '-';
    }
    return this.sortDirection() === 'asc' ? '^' : 'v';
  }

  isSortedBy(field: TaskListSortField): boolean {
    return this.sortField() === field;
  }

  hasPreviousPage(): boolean {
    return this.page() > 1;
  }

  hasNextPage(): boolean {
    return this.page() < this.totalPages();
  }

  private loadAssignees(): void {
    this.api.get<PaginatedResponse<User>>('/auth/users/', { page_size: 100 }).subscribe({
      next: (response) =>
        this.assignees.set(
          [...response.results].sort((left, right) => this.assigneeLabel(left).localeCompare(this.assigneeLabel(right))),
        ),
      error: () => this.notifications.error('Unable to load assignee filters right now.'),
    });
  }

  private loadSprints(): void {
    this.api.get<PaginatedResponse<Sprint>>(`/projects/${this.projectId}/sprints/`, { page_size: 100 }).subscribe({
      next: (response) => this.sprints.set(response.results),
      error: () => this.notifications.error('Unable to load sprint filters right now.'),
    });
  }

  private loadTasks(): void {
    this.loading.set(true);
    this.api
      .get<PaginatedResponse<Task>>(`/projects/${this.projectId}/tasks/`, {
        page: this.page(),
        page_size: this.pageSize,
        status: this.statusFilter(),
        priority: this.priorityFilter(),
        assignee_id: this.assigneeFilter(),
        sprint_id: this.sprintFilter(),
        search: this.searchTerm(),
        ordering: `${this.sortDirection() === 'desc' ? '-' : ''}${this.sortField()}`,
      })
      .subscribe({
        next: (response) => {
          this.tasks.set(response.results);
          this.count.set(response.count);
        },
        error: () => this.notifications.error('Unable to load project tasks right now.'),
      })
      .add(() => this.loading.set(false));
  }
}
