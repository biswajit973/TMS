import { CommonModule } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';

import { ActivityLog } from '../../core/models/activity.model';
import { Task } from '../../core/models/task.model';
import { ApiService } from '../../core/services/api.service';
import { NotificationService } from '../../core/services/notification.service';
import { LoadingSpinnerComponent } from '../../shared/components/loading-spinner/loading-spinner.component';
import { MyTasksComponent } from './widgets/my-tasks/my-tasks.component';
import { RecentActivityComponent } from './widgets/recent-activity/recent-activity.component';
import { StatsCardsComponent } from './widgets/stats-cards/stats-cards.component';
import { TaskDistributionComponent } from './widgets/task-distribution/task-distribution.component';
import { TimeAllocationComponent, TimeAllocationEntry } from './widgets/time-allocation/time-allocation.component';


interface DashboardStats {
  total_tasks: number;
  by_status: Record<string, number>;
  overdue_count: number;
  my_tasks_count: number;
  my_tasks: Task[];
  team_time_allocation: TimeAllocationEntry[];
  recent_activity: ActivityLog[];
}


@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    LoadingSpinnerComponent,
    StatsCardsComponent,
    TaskDistributionComponent,
    RecentActivityComponent,
    MyTasksComponent,
    TimeAllocationComponent,
  ],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.scss',
})
export class DashboardComponent {
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);

  readonly loading = signal(true);
  readonly stats = signal<DashboardStats>({
    total_tasks: 0,
    by_status: { open: 0, in_progress: 0, blocked: 0, resolved: 0 },
    overdue_count: 0,
    my_tasks_count: 0,
    my_tasks: [],
    team_time_allocation: [],
    recent_activity: [],
  });
  readonly myTasks = signal<Task[]>([]);
  readonly cards = computed(() => [
    { label: 'Total', value: this.stats().total_tasks },
    { label: 'Open', value: this.stats().by_status['open'] ?? 0 },
    { label: 'In Progress', value: this.stats().by_status['in_progress'] ?? 0 },
    { label: 'Blocked', value: this.stats().by_status['blocked'] ?? 0 },
    { label: 'Resolved', value: this.stats().by_status['resolved'] ?? 0 },
  ]);

  constructor() {
    this.api.get<DashboardStats>('/dashboard/stats/').subscribe({
      next: (stats) => {
        this.stats.set(stats);
        this.myTasks.set(stats.my_tasks);
      },
      error: () => this.notifications.error('Unable to load dashboard statistics right now.'),
    }).add(() => this.loading.set(false));
  }
}
