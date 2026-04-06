import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';

import { ActivityLog } from '../../../core/models/activity.model';
import { PaginatedResponse } from '../../../core/models/api-response.model';
import { ApiService } from '../../../core/services/api.service';
import { NotificationService } from '../../../core/services/notification.service';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';
import { RelativeTimePipe } from '../../../shared/pipes/relative-time.pipe';


@Component({
  selector: 'app-activity-feed',
  standalone: true,
  imports: [CommonModule, LoadingSpinnerComponent, RelativeTimePipe],
  templateUrl: './activity-feed.component.html',
  styleUrl: './activity-feed.component.scss',
})
export class ActivityFeedComponent {
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);

  readonly loading = signal(true);
  readonly entries = signal<ActivityLog[]>([]);
  readonly page = signal(1);
  readonly count = signal(0);
  readonly hasNext = signal(false);
  readonly hasPrevious = signal(false);

  constructor() {
    this.loadPage(1);
  }

  loadPage(page: number): void {
    this.loading.set(true);
    this.api.get<PaginatedResponse<ActivityLog>>('/activity/', { page, page_size: 20 }).subscribe({
      next: (response) => {
        this.entries.set(response.results);
        this.page.set(page);
        this.count.set(response.count);
        this.hasNext.set(Boolean(response.next));
        this.hasPrevious.set(Boolean(response.previous));
      },
      error: () => this.notifications.error('Unable to load the activity feed right now.'),
    }).add(() => this.loading.set(false));
  }

  actionSummary(item: ActivityLog): string {
    const actor = item.user.first_name || item.user.username;
    const fieldLabel = item.field_changed ? item.field_changed.replace(/_/g, ' ') : 'item';

    switch (item.action) {
      case 'created':
        return `${actor} created a record`;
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
        return `${actor} deleted a record`;
      default:
        return `${actor} performed ${item.action.replace(/_/g, ' ')}`;
    }
  }

  contextLabel(item: ActivityLog): string {
    const segments: string[] = [];

    if (item.project_key || item.project_name) {
      segments.push(item.project_key || item.project_name || '');
    }
    if (item.task_title) {
      segments.push(item.task_title);
    } else if (item.task_id) {
      segments.push(`Task #${item.task_id}`);
    }

    return segments.length ? segments.join(' / ') : 'System activity';
  }

  valueChangeLabel(item: ActivityLog): string {
    if (!item.old_value && !item.new_value) {
      return 'No field values recorded';
    }
    return `${item.old_value ?? 'none'} -> ${item.new_value ?? 'none'}`;
  }

  trackByEntry(_: number, entry: ActivityLog): number {
    return entry.id;
  }
}
