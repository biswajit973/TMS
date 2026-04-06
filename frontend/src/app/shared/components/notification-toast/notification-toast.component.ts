import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';

import { NotificationMessage, NotificationService } from '../../../core/services/notification.service';


@Component({
  selector: 'app-notification-toast',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="toast-container" role="status" aria-live="polite">
      @for (notification of notifications(); track notification.createdAt) {
        <div
          class="toast"
          [class.toast-success]="notification.type === 'success'"
          [class.toast-error]="notification.type === 'error'"
          [class.toast-info]="notification.type === 'info'"
        >
          <span class="toast-icon">{{ iconFor(notification) }}</span>
          <span class="toast-message">{{ notification.message }}</span>
          <button class="toast-dismiss" (click)="dismiss(notification)" aria-label="Dismiss">&times;</button>
        </div>
      }
    </div>
  `,
  styles: [`
    .toast-container {
      position: fixed;
      top: 20px;
      right: 20px;
      z-index: 9999;
      display: flex;
      flex-direction: column;
      gap: 10px;
      max-width: 400px;
      pointer-events: none;
    }

    .toast {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 14px 18px;
      border-radius: 14px;
      font-size: 0.9rem;
      font-weight: 500;
      pointer-events: auto;
      backdrop-filter: blur(20px) saturate(1.3);
      box-shadow: 0 14px 40px rgba(15, 23, 42, 0.15);
      animation: toast-slide-in 0.35s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .toast-success {
      background: rgba(22, 163, 74, 0.14);
      border: 1px solid rgba(22, 163, 74, 0.25);
      color: #15803d;
    }

    .toast-error {
      background: rgba(220, 38, 38, 0.14);
      border: 1px solid rgba(220, 38, 38, 0.25);
      color: #b91c1c;
    }

    .toast-info {
      background: rgba(37, 99, 235, 0.12);
      border: 1px solid rgba(37, 99, 235, 0.2);
      color: #1e40af;
    }

    .toast-icon {
      font-size: 1.15rem;
      flex-shrink: 0;
    }

    .toast-message {
      flex: 1;
      line-height: 1.35;
    }

    .toast-dismiss {
      background: none;
      border: none;
      cursor: pointer;
      font-size: 1.2rem;
      opacity: 0.5;
      padding: 0 2px;
      line-height: 1;
      color: inherit;
      transition: opacity 0.15s ease;
    }

    .toast-dismiss:hover {
      opacity: 1;
    }

    @keyframes toast-slide-in {
      from {
        opacity: 0;
        transform: translateX(40px) scale(0.95);
      }
      to {
        opacity: 1;
        transform: translateX(0) scale(1);
      }
    }
  `],
})
export class NotificationToastComponent {
  private readonly notificationService = inject(NotificationService);
  readonly notifications = this.notificationService.notifications;

  iconFor(notification: NotificationMessage): string {
    switch (notification.type) {
      case 'success': return '✓';
      case 'error': return '✕';
      case 'info': return 'ℹ';
      default: return '';
    }
  }

  dismiss(notification: NotificationMessage): void {
    this.notificationService.remove(notification);
  }
}
