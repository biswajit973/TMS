import { Component, Input } from '@angular/core';

import { TASK_STATUS_LABELS, TaskStatus } from '../../../core/models/task.model';


@Component({
  selector: 'app-status-badge',
  standalone: true,
  template: `<span class="badge" [style.--badge-color]="color">{{ label }}</span>`,
  styles: [
    `
      .badge {
        display: inline-flex;
        padding: 6px 10px;
        border-radius: 999px;
        background: color-mix(in srgb, var(--badge-color) 12%, white);
        color: var(--badge-color);
        font-size: 0.82rem;
        font-weight: 600;
      }
    `,
  ],
})
export class StatusBadgeComponent {
  @Input() status: TaskStatus = 'open';

  get label(): string {
    return TASK_STATUS_LABELS[this.status];
  }

  get color(): string {
    return (
      {
        open: 'var(--status-open)',
        in_progress: 'var(--status-in-progress)',
        blocked: 'var(--status-blocked)',
        resolved: 'var(--status-resolved)',
      } as const
    )[this.status];
  }
}
