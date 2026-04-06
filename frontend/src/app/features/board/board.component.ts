import { CommonModule } from '@angular/common';
import { CdkDragDrop, moveItemInArray, transferArrayItem } from '@angular/cdk/drag-drop';
import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';

import { Task, TaskBoard, TaskStatus } from '../../core/models/task.model';
import { ApiService } from '../../core/services/api.service';
import { NotificationService } from '../../core/services/notification.service';
import { LoadingSpinnerComponent } from '../../shared/components/loading-spinner/loading-spinner.component';
import { TaskCreatePanelComponent } from '../tasks/task-create-panel/task-create-panel.component';
import { BoardColumnComponent } from './board-column/board-column.component';
import { TaskDetailComponent } from '../tasks/task-detail/task-detail.component';


@Component({
  selector: 'app-board',
  standalone: true,
  imports: [
    CommonModule,
    LoadingSpinnerComponent,
    BoardColumnComponent,
    TaskCreatePanelComponent,
    TaskDetailComponent,
  ],
  templateUrl: './board.component.html',
  styleUrl: './board.component.scss',
})
export class BoardComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);
  readonly projectId = Number(this.route.parent?.snapshot.paramMap.get('id'));

  readonly loading = signal(true);
  readonly createPanelOpen = signal(false);
  readonly board = signal<TaskBoard>({
    open: [],
    in_progress: [],
    blocked: [],
    resolved: [],
  });
  readonly selectedTask = signal<Task | null>(null);

  readonly columns: Array<{ key: TaskStatus; label: string }> = [
    { key: 'open', label: 'Open' },
    { key: 'in_progress', label: 'In Progress' },
    { key: 'blocked', label: 'Blocked' },
    { key: 'resolved', label: 'Resolved' },
  ];

  constructor() {
    this.reload();
  }

  get dropListIds(): string[] {
    return this.columns.map((column) => column.key);
  }

  onTaskDropped(event: CdkDragDrop<Task[]>, status: TaskStatus): void {
    if (event.previousContainer === event.container) {
      moveItemInArray(event.container.data, event.previousIndex, event.currentIndex);
    } else {
      transferArrayItem(event.previousContainer.data, event.container.data, event.previousIndex, event.currentIndex);
    }

    const movedTask = event.container.data[event.currentIndex];
    movedTask.status = status;
    movedTask.position = event.currentIndex;
    this.board.update((current) => ({ ...current }));

    this.api.patch<Task>(`/tasks/${movedTask.id}/reorder/`, { status, position: event.currentIndex }).subscribe({
      error: () => {
        this.notifications.error('Unable to persist the card move. Reloading board.');
        this.reload();
      },
    });
  }

  openTask(task: Task): void {
    this.selectedTask.set(task);
  }

  handleTaskUpdated(task: Task): void {
    this.selectedTask.set(task);
    this.reload();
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
    this.reload();
  }

  closeTaskDetail(): void {
    this.selectedTask.set(null);
  }

  private reload(): void {
    this.loading.set(true);
    this.api.get<TaskBoard>(`/projects/${this.projectId}/board/`).subscribe({
      next: (board) => this.board.set(board),
      error: () => this.notifications.error('Unable to load the board right now.'),
    }).add(() => this.loading.set(false));
  }
}
