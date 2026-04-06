import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { PaginatedResponse } from '../../../core/models/api-response.model';
import { User } from '../../../core/models/user.model';
import { ApiService } from '../../../core/services/api.service';
import { NotificationService } from '../../../core/services/notification.service';
import { AvatarComponent } from '../../../shared/components/avatar/avatar.component';
import { LoadingSpinnerComponent } from '../../../shared/components/loading-spinner/loading-spinner.component';


@Component({
  selector: 'app-user-management',
  standalone: true,
  imports: [CommonModule, FormsModule, AvatarComponent, LoadingSpinnerComponent],
  templateUrl: './user-management.component.html',
  styleUrl: './user-management.component.scss',
})
export class UserManagementComponent {
  private readonly api = inject(ApiService);
  private readonly notifications = inject(NotificationService);

  readonly loading = signal(true);
  readonly users = signal<User[]>([]);

  constructor() {
    this.loadUsers();
  }

  saveRole(user: User, role: User['role']): void {
    this.api.patch<User>(`/auth/users/${user.id}/`, { role }).subscribe({
      next: (updated) => {
        this.users.update((current) => current.map((item) => (item.id === updated.id ? updated : item)));
        this.notifications.success(`Updated role for ${updated.username}.`);
      },
      error: () => this.notifications.error('Unable to update the user role.'),
    });
  }

  private loadUsers(): void {
    this.loading.set(true);
    this.api.get<PaginatedResponse<User>>('/auth/users/').subscribe({
      next: (response) => this.users.set(response.results),
      error: () => this.notifications.error('Unable to load users right now.'),
    }).add(() => this.loading.set(false));
  }
}
