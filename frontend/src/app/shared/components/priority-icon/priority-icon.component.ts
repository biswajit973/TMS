import { Component, Input } from '@angular/core';

import { TaskPriority } from '../../../core/models/task.model';


@Component({
  selector: 'app-priority-icon',
  standalone: true,
  template: `
    <span class="priority" [style.color]="color" [attr.title]="priority">
      {{ symbol }}
    </span>
  `,
  styles: [
    `
      .priority {
        font-weight: 800;
        font-size: 1rem;
      }
    `,
  ],
})
export class PriorityIconComponent {
  @Input() priority: TaskPriority = 'medium';

  get symbol(): string {
    return this.priority === 'critical' ? '!!!' : this.priority === 'high' ? '!!' : this.priority === 'medium' ? '!' : '·';
  }

  get color(): string {
    return (
      {
        low: 'var(--priority-low)',
        medium: 'var(--priority-medium)',
        high: 'var(--priority-high)',
        critical: 'var(--priority-critical)',
      } as const
    )[this.priority];
  }
}

