import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { RouterLink } from '@angular/router';

import { TASK_STATUS_LABELS, Task } from '../../../../core/models/task.model';
import { RelativeTimePipe } from '../../../../shared/pipes/relative-time.pipe';


@Component({
  selector: 'app-my-tasks',
  standalone: true,
  imports: [CommonModule, RouterLink, RelativeTimePipe],
  template: `
    <section class="app-card widget">
      <header class="widget-header">
        <h3>My Tasks</h3>
        <a *ngIf="projectId" [routerLink]="['/projects', projectId, 'tasks']">View all</a>
      </header>

      <div *ngIf="tasks.length; else empty">
        <article *ngFor="let task of tasks" class="task-row">
          <strong>{{ task.title }}</strong>
          <span>
            {{ statusLabel(task) }}
            <ng-container *ngIf="task.sprint"> • {{ task.sprint.name }}</ng-container>
            <ng-container *ngIf="task.remaining_hours"> • {{ task.remaining_hours }}h left</ng-container>
            • {{ task.updated_at | relativeTime }}
          </span>
        </article>
      </div>

      <ng-template #empty>
        <p class="empty">Assigned work will appear here once tasks or subtasks are routed to you.</p>
      </ng-template>
    </section>
  `,
  styles: [
    `
      .widget {
        padding: 20px;
      }

      .widget-header {
        display: flex;
        justify-content: space-between;
        gap: 12px;
        margin-bottom: 16px;
      }

      .widget-header h3 {
        margin: 0;
      }

      .widget-header a,
      .task-row span,
      .empty {
        color: var(--color-text-secondary);
      }

      .task-row {
        display: grid;
        gap: 4px;
        padding-bottom: 12px;
        margin-bottom: 12px;
        border-bottom: 1px solid var(--color-border);
      }

      .task-row:last-child {
        border-bottom: 0;
        margin-bottom: 0;
        padding-bottom: 0;
      }
    `,
  ],
})
export class MyTasksComponent {
  @Input() tasks: Task[] = [];
  @Input() projectId?: number;

  statusLabel(task: Task): string {
    return TASK_STATUS_LABELS[task.status];
  }
}
