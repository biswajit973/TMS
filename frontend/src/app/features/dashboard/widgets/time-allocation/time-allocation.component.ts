import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';

import { TASK_STATUS_LABELS, TaskStatus } from '../../../../core/models/task.model';
import { User } from '../../../../core/models/user.model';


interface AllocationTaskSummary {
  id: number;
  title: string;
  status: TaskStatus;
  sprint_name: string | null;
}

export interface TimeAllocationEntry {
  user: User;
  estimated_hours: number;
  logged_hours: number;
  remaining_hours: number;
  tasks: AllocationTaskSummary[];
}


@Component({
  selector: 'app-time-allocation',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="app-card widget">
      <header class="widget-header">
        <div>
          <h3>Team Time Allocation</h3>
          <p>See who is carrying the current workload, how much is logged, and what remains.</p>
        </div>
      </header>

      <div *ngIf="entries.length; else empty" class="allocation-list">
        <article *ngFor="let entry of entries" class="allocation-row">
          <div class="row-head">
            <div>
              <strong>{{ assigneeLabel(entry.user) }}</strong>
              <p>{{ entry.tasks.length }} assigned work items</p>
            </div>
            <div class="row-metrics">
              <span>{{ entry.logged_hours }}h logged</span>
              <span>{{ entry.remaining_hours }}h left</span>
            </div>
          </div>

          <div class="track">
            <div class="fill logged" [style.width.%]="barPercent(entry.logged_hours, entry.estimated_hours)"></div>
            <div class="fill remaining" [style.width.%]="barPercent(entry.remaining_hours, entry.estimated_hours)"></div>
          </div>

          <div class="task-chips">
            <span *ngFor="let task of entry.tasks" class="task-chip">
              {{ task.title }} · {{ statusLabel(task.status) }}<ng-container *ngIf="task.sprint_name"> · {{ task.sprint_name }}</ng-container>
            </span>
          </div>
        </article>
      </div>

      <ng-template #empty>
        <p class="empty">Time allocations will appear once tasks and subtasks are assigned to the team.</p>
      </ng-template>
    </section>
  `,
  styles: [
    `
      .widget {
        padding: 20px;
      }

      .widget-header h3,
      .widget-header p,
      .row-head strong,
      .row-head p {
        margin: 0;
      }

      .widget-header p,
      .row-head p,
      .row-metrics span,
      .empty {
        color: var(--color-text-secondary);
      }

      .allocation-list {
        display: grid;
        gap: 14px;
        margin-top: 16px;
      }

      .allocation-row {
        display: grid;
        gap: 12px;
        padding: 16px;
        border-radius: 16px;
        border: 1px solid var(--color-border);
        background: rgba(255, 255, 255, 0.78);
      }

      .row-head,
      .row-metrics,
      .task-chips {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
        justify-content: space-between;
      }

      .track {
        position: relative;
        display: flex;
        height: 10px;
        border-radius: 999px;
        background: #e7edf6;
        overflow: hidden;
      }

      .fill.logged {
        background: linear-gradient(90deg, #0a84ff, #3b82f6);
      }

      .fill.remaining {
        background: linear-gradient(90deg, #f59e0b, #fb923c);
      }

      .task-chip {
        display: inline-flex;
        align-items: center;
        padding: 6px 10px;
        border-radius: 999px;
        background: #f8fafc;
        border: 1px solid rgba(98, 111, 141, 0.12);
        font-size: 0.78rem;
      }
    `,
  ],
})
export class TimeAllocationComponent {
  @Input() entries: TimeAllocationEntry[] = [];

  assigneeLabel(user: User): string {
    return [user.first_name, user.last_name].filter(Boolean).join(' ').trim() || user.username;
  }

  statusLabel(status: TaskStatus): string {
    return TASK_STATUS_LABELS[status];
  }

  barPercent(value: number, total: number): number {
    const safeTotal = total || value || 1;
    return Math.min(100, Math.round((value / safeTotal) * 100));
  }
}
