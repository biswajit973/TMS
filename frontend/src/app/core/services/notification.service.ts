import { Injectable, signal } from '@angular/core';


export interface NotificationMessage {
  type: 'success' | 'error' | 'info';
  message: string;
  createdAt: number;
}


@Injectable({ providedIn: 'root' })
export class NotificationService {
  private readonly notificationState = signal<NotificationMessage[]>([]);
  readonly notifications = this.notificationState.asReadonly();

  success(message: string): void {
    this.push('success', message);
  }

  error(message: string): void {
    this.push('error', message);
  }

  info(message: string): void {
    this.push('info', message);
  }

  remove(item: NotificationMessage): void {
    this.notificationState.update((current) => current.filter((n) => n !== item));
  }

  private push(type: NotificationMessage['type'], message: string): void {
    const item = { type, message, createdAt: Date.now() };
    this.notificationState.update((current) => [item, ...current].slice(0, 5));
    console[type === 'error' ? 'error' : 'log'](`[${type}] ${message}`);

    // Auto-dismiss after 5 seconds
    setTimeout(() => this.remove(item), 5000);
  }
}

