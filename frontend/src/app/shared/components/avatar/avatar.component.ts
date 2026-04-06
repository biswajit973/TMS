import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';

import { User } from '../../../core/models/user.model';


@Component({
  selector: 'app-avatar',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="avatar" [class.sm]="size === 'sm'" [class.lg]="size === 'lg'">
      <img *ngIf="user?.avatar_url; else initialsTpl" [src]="user?.avatar_url ?? ''" [alt]="label" />
      <ng-template #initialsTpl>{{ initials }}</ng-template>
    </div>
  `,
  styles: [
    `
      .avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #dbe4ff, #eef2ff);
        color: #312e81;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        overflow: hidden;
      }

      .avatar.sm {
        width: 32px;
        height: 32px;
      }

      .avatar.lg {
        width: 52px;
        height: 52px;
      }

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
    `,
  ],
})
export class AvatarComponent {
  @Input() user: User | null = null;
  @Input() size: 'sm' | 'md' | 'lg' = 'md';

  get initials(): string {
    const first = this.user?.first_name?.[0] ?? this.user?.username?.[0] ?? '?';
    const last = this.user?.last_name?.[0] ?? '';
    return `${first}${last}`.toUpperCase();
  }

  get label(): string {
    return this.user?.username ?? 'User avatar';
  }
}

