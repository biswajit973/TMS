import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnChanges, Output, SimpleChanges, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { forkJoin } from 'rxjs';

import { ActivityLog } from '../../../core/models/activity.model';
import { PaginatedResponse } from '../../../core/models/api-response.model';
import { Comment } from '../../../core/models/comment.model';
import { Label, Sprint, Task, TaskUpsertPayload } from '../../../core/models/task.model';
import { User } from '../../../core/models/user.model';
import { ApiService } from '../../../core/services/api.service';
import { AuthService } from '../../../core/services/auth.service';
import { NotificationService } from '../../../core/services/notification.service';
import { AvatarComponent } from '../../../shared/components/avatar/avatar.component';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';
import { PriorityIconComponent } from '../../../shared/components/priority-icon/priority-icon.component';
import { StatusBadgeComponent } from '../../../shared/components/status-badge/status-badge.component';
import { RelativeTimePipe } from '../../../shared/pipes/relative-time.pipe';
import { ConfirmDialogComponent } from '../../../shared/components/confirm-dialog/confirm-dialog.component';
import { TaskFormComponent } from '../task-form/task-form.component';


@Component({
  selector: 'app-task-detail',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    AvatarComponent,
    LoadingSpinnerComponent,
    PriorityIconComponent,
    StatusBadgeComponent,
    RelativeTimePipe,
    TaskFormComponent,
    ConfirmDialogComponent,
  ],
  templateUrl: './task-detail.component.html',
  styleUrl: './task-detail.component.scss',
})
export class TaskDetailComponent implements OnChanges {
  private readonly api = inject(ApiService);
  private readonly auth = inject(AuthService);
  private readonly notifications = inject(NotificationService);

  @Input() task: Task | null = null;
  @Output() closed = new EventEmitter<void>();
  @Output() taskUpdated = new EventEmitter<Task>();

  readonly currentUser = this.auth.currentUser();
  readonly taskState = signal<Task | null>(null);
  readonly taskTrail = signal<Task[]>([]);
  readonly comments = signal<Comment[]>([]);
  readonly activity = signal<ActivityLog[]>([]);
  readonly availableLabels = signal<Label[]>([]);
  readonly availableAssignees = signal<User[]>([]);
  readonly availableSprints = signal<Sprint[]>([]);
  readonly loading = signal(false);
  readonly savingTask = signal(false);
  readonly commentSaving = signal(false);
  readonly commentDraft = signal('');
  readonly editingCommentId = signal<number | null>(null);
  readonly editingCommentDraft = signal('');
  readonly commentToDelete = signal<Comment | null>(null);

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['task']) {
      const nextTask = changes['task'].currentValue as Task | null;
      if (nextTask) {
        this.taskTrail.set([]);
        this.loadTaskContext(nextTask.id);
      } else {
        this.resetState();
      }
    }
  }

  saveTask(changes: TaskUpsertPayload): void {
    const currentTask = this.taskState();
    if (!currentTask || this.savingTask()) {
      return;
    }

    this.savingTask.set(true);
    this.api.patch<Task>(`/tasks/${currentTask.id}/`, changes).subscribe({
      next: (updatedTask) => {
        this.taskState.set(updatedTask);
        if (this.task?.id === updatedTask.id || updatedTask.parent_task === null) {
          this.taskUpdated.emit(updatedTask);
        }
        this.notifications.success('Task updated.');
        this.loadActivity(updatedTask.id);
      },
      error: () => this.notifications.error('Unable to save task changes right now.'),
    }).add(() => this.savingTask.set(false));
  }

  addComment(): void {
    const currentTask = this.taskState();
    const content = this.commentDraft().trim();
    if (!currentTask || !content || this.commentSaving()) {
      return;
    }

    this.commentSaving.set(true);
    this.api.post<Comment>(`/tasks/${currentTask.id}/comments/`, { content }).subscribe({
      next: () => {
        this.commentDraft.set('');
        this.notifications.success('Comment added.');
        this.loadComments(currentTask.id);
        this.loadActivity(currentTask.id);
      },
      error: () => this.notifications.error('Unable to add the comment right now.'),
    }).add(() => this.commentSaving.set(false));
  }

  startCommentEdit(comment: Comment): void {
    this.editingCommentId.set(comment.id);
    this.editingCommentDraft.set(comment.content);
  }

  cancelCommentEdit(): void {
    this.editingCommentId.set(null);
    this.editingCommentDraft.set('');
  }

  saveComment(comment: Comment): void {
    const content = this.editingCommentDraft().trim();
    if (!content) {
      return;
    }

    this.api.patch<Comment>(`/comments/${comment.id}/`, { content }).subscribe({
      next: () => {
        this.notifications.success('Comment updated.');
        this.cancelCommentEdit();
        this.loadComments(comment.task_id);
      },
      error: () => this.notifications.error('Unable to update the comment right now.'),
    });
  }

  deleteComment(comment: Comment): void {
    this.commentToDelete.set(comment);
  }

  confirmDeleteComment(confirmed: boolean): void {
    const comment = this.commentToDelete();
    this.commentToDelete.set(null);

    if (!confirmed || !comment) {
      return;
    }

    this.api.delete(`/comments/${comment.id}/`).subscribe({
      next: () => {
        this.notifications.success('Comment deleted.');
        this.loadComments(comment.task_id);
      },
      error: () => this.notifications.error('Unable to delete the comment right now.'),
    });
  }

  canManageComment(comment: Comment): boolean {
    const currentUser = this.currentUser();
    if (!currentUser) {
      return false;
    }
    return currentUser.id === comment.author.id || currentUser.role === 'admin';
  }

  isCommentAuthor(comment: Comment): boolean {
    return this.currentUser()?.id === comment.author.id;
  }

  activitySummary(item: ActivityLog): string {
    const actor = item.user.first_name || item.user.username;
    const fieldLabel = item.field_changed ? item.field_changed.replace('_', ' ') : 'task';

    switch (item.action) {
      case 'created':
        return `${actor} created this task`;
      case 'commented':
        return `${actor} added a comment`;
      case 'assigned':
        return `${actor} changed the assignee`;
      case 'status_changed':
        return `${actor} changed status from ${item.old_value ?? 'none'} to ${item.new_value ?? 'none'}`;
      case 'priority_changed':
        return `${actor} changed priority from ${item.old_value ?? 'none'} to ${item.new_value ?? 'none'}`;
      case 'updated':
        return `${actor} updated ${fieldLabel}`;
      case 'deleted':
        return `${actor} deleted this task`;
      default:
        return `${actor} performed ${item.action.replace('_', ' ')}`;
    }
  }

  assigneeLabel(user: User | null | undefined): string {
    if (!user) {
      return 'Unassigned';
    }
    return [user.first_name, user.last_name].filter(Boolean).join(' ').trim() || user.username;
  }

  openSubtask(task: Task): void {
    const currentTask = this.taskState();
    if (!currentTask) {
      return;
    }

    this.taskTrail.update((current) => [...current, currentTask]);
    this.loadTaskContext(task.id);
  }

  canGoBack(): boolean {
    return this.taskTrail().length > 0;
  }

  goBack(): void {
    const trail = this.taskTrail();
    const previousTask = trail[trail.length - 1];
    if (!previousTask) {
      return;
    }

    this.taskTrail.set(trail.slice(0, -1));
    this.loadTaskContext(previousTask.id);
  }

  trackByComment(_: number, comment: Comment): number {
    return comment.id;
  }

  trackByActivity(_: number, item: ActivityLog): number {
    return item.id;
  }

  trackBySubtask(_: number, task: Task): number {
    return task.id;
  }

  private loadTaskContext(taskId: number): void {
    const projectId = this.task?.project_id ?? this.taskState()?.project_id;
    if (!projectId) {
      return;
    }

    this.loading.set(true);
    forkJoin({
      task: this.api.get<Task>(`/tasks/${taskId}/`),
      comments: this.api.get<PaginatedResponse<Comment>>(`/tasks/${taskId}/comments/`),
      activity: this.api.get<PaginatedResponse<ActivityLog>>(`/tasks/${taskId}/activity/`),
      labels: this.api.get<PaginatedResponse<Label>>(`/projects/${projectId}/labels/`, { page_size: 100 }),
      sprints: this.api.get<PaginatedResponse<Sprint>>(`/projects/${projectId}/sprints/`, { page_size: 100 }),
      users: this.api.get<PaginatedResponse<User>>('/auth/users/', { page_size: 100 }),
    }).subscribe({
      next: ({ task, comments, activity, labels, sprints, users }) => {
        this.taskState.set(task);
        this.comments.set(comments.results);
        this.activity.set(activity.results);
        this.availableLabels.set(labels.results);
        this.availableSprints.set(sprints.results);
        this.availableAssignees.set(users.results);
      },
      error: () => this.notifications.error('Unable to load task details right now.'),
    }).add(() => this.loading.set(false));
  }

  private loadComments(taskId: number): void {
    this.api.get<PaginatedResponse<Comment>>(`/tasks/${taskId}/comments/`).subscribe({
      next: (response) => this.comments.set(response.results),
    });
  }

  private loadActivity(taskId: number): void {
    this.api.get<PaginatedResponse<ActivityLog>>(`/tasks/${taskId}/activity/`).subscribe({
      next: (response) => this.activity.set(response.results),
    });
  }

  private resetState(): void {
    this.taskState.set(null);
    this.taskTrail.set([]);
    this.comments.set([]);
    this.activity.set([]);
    this.availableLabels.set([]);
    this.availableSprints.set([]);
    this.availableAssignees.set([]);
    this.commentDraft.set('');
    this.commentToDelete.set(null);
    this.cancelCommentEdit();
    this.loading.set(false);
    this.savingTask.set(false);
    this.commentSaving.set(false);
  }
}
