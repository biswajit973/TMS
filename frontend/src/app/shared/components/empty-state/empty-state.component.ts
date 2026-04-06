import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, Output } from '@angular/core';


@Component({
  selector: 'app-empty-state',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="app-card empty-state">
      <div class="icon">{{ icon }}</div>
      <h3>{{ message }}</h3>
      <button *ngIf="actionLabel" type="button" class="button-primary" (click)="action.emit()">
        {{ actionLabel }}
      </button>
    </section>
  `,
  styles: [
    `
      .empty-state {
        display: grid;
        gap: 12px;
        place-items: center;
        padding: 40px 24px;
        text-align: center;
      }

      .icon {
        width: 56px;
        height: 56px;
        border-radius: 18px;
        display: grid;
        place-items: center;
        background: #eef2ff;
        color: #3730a3;
        font-size: 1.5rem;
      }

      h3 {
        margin: 0;
      }
    `,
  ],
})
export class EmptyStateComponent {
  @Input() icon = '•';
  @Input() message = 'Nothing to show yet.';
  @Input() actionLabel?: string;
  @Output() action = new EventEmitter<void>();
}
