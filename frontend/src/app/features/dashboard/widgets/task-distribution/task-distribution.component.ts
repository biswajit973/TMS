import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';

import { TASK_STATUS_LABELS, TaskStatus } from '../../../../core/models/task.model';


@Component({
  selector: 'app-task-distribution',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="app-card widget">
      <header>
        <h3>Task Distribution</h3>
      </header>
      <div class="bar-list">
        <div class="bar-row" *ngFor="let item of entries">
          <span>{{ item.label }}</span>
          <div class="track">
            <div class="fill" [style.width.%]="item.percent" [style.background]="item.color"></div>
          </div>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
    </section>
  `,
  styles: [
    `
      .widget {
        padding: 20px;
      }

      h3 {
        margin: 0 0 18px;
      }

      .bar-list {
        display: grid;
        gap: 12px;
      }

      .bar-row {
        display: grid;
        grid-template-columns: 110px minmax(0, 1fr) 40px;
        align-items: center;
        gap: 12px;
      }

      .track {
        height: 10px;
        border-radius: 999px;
        background: #edf2f7;
        overflow: hidden;
      }

      .fill {
        height: 100%;
        border-radius: inherit;
        background: var(--color-accent);
      }
    `,
  ],
})
export class TaskDistributionComponent {
  @Input() byStatus: Record<string, number> = {};

  get entries(): Array<{ label: string; value: number; percent: number; color: string }> {
    const total = Object.values(this.byStatus).reduce((sum, value) => sum + value, 0) || 1;
    return Object.entries(this.byStatus).map(([label, value]) => ({
      label: TASK_STATUS_LABELS[label as TaskStatus] ?? label.replace('_', ' '),
      value,
      percent: Math.round((value / total) * 100),
      color: this.colorFor(label as TaskStatus),
    }));
  }

  private colorFor(status: TaskStatus): string {
    return (
      {
        open: 'var(--status-open)',
        in_progress: 'var(--status-in-progress)',
        blocked: 'var(--status-blocked)',
        resolved: 'var(--status-resolved)',
      } as const
    )[status];
  }
}
