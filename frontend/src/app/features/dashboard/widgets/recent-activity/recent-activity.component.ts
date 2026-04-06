import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';

import { ActivityLog } from '../../../../core/models/activity.model';
import { RelativeTimePipe } from '../../../../shared/pipes/relative-time.pipe';


@Component({
  selector: 'app-recent-activity',
  standalone: true,
  imports: [CommonModule, RelativeTimePipe],
  template: `
    <section class="app-card widget">
      <header>
        <h3>Recent Activity</h3>
      </header>
      <div class="activity-list">
        <article *ngFor="let item of activities" class="activity-row">
          <strong>{{ item.user.first_name || item.user.username }}</strong>
          <span>{{ item.action.replace('_', ' ') }}</span>
          <time>{{ item.created_at | relativeTime }}</time>
        </article>
      </div>
    </section>
  `,
  styles: [
    `
      .widget {
        padding: 20px;
      }

      .activity-list {
        display: grid;
        gap: 12px;
      }

      .activity-row {
        display: grid;
        gap: 4px;
        padding-bottom: 12px;
        border-bottom: 1px solid var(--color-border);
      }

      .activity-row:last-child {
        border-bottom: 0;
        padding-bottom: 0;
      }

      span,
      time {
        color: var(--color-text-secondary);
      }
    `,
  ],
})
export class RecentActivityComponent {
  @Input() activities: ActivityLog[] = [];
}

