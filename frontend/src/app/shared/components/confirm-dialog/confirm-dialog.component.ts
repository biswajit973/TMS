import { Component, EventEmitter, Input, Output } from '@angular/core';


@Component({
  selector: 'app-confirm-dialog',
  standalone: true,
  template: `
    <div class="confirm-overlay">
      <div class="confirm-backdrop" (click)="confirmed.emit(false)"></div>
      <section class="app-card dialog">
        <h3>{{ title }}</h3>
        <p>{{ message }}</p>
        <div class="actions">
          <button type="button" class="button-secondary" (click)="confirmed.emit(false)">Cancel</button>
          <button type="button" class="button-danger" (click)="confirmed.emit(true)">Confirm</button>
        </div>
      </section>
    </div>
  `,
  styles: [
    `
      .confirm-overlay {
        position: fixed;
        inset: 0;
        z-index: 10000;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .confirm-backdrop {
        position: absolute;
        inset: 0;
        background: rgba(10, 15, 25, 0.4);
        backdrop-filter: blur(4px);
      }
      .dialog {
        position: relative;
        z-index: 10001;
        width: 100%;
        max-width: 400px;
        display: grid;
        gap: 16px;
        padding: 24px;
        animation: pull-up-center 0.3s cubic-bezier(0.16, 1, 0.3, 1);
      }

      @keyframes pull-up-center {
        0% { transform: translateY(20px) scale(0.95); opacity: 0; }
        100% { transform: translateY(0) scale(1); opacity: 1; }
      }

      h3, p { margin: 0; }
      p { color: var(--color-text-secondary); line-height: 1.5; }

      .actions {
        display: flex;
        gap: 12px;
        justify-content: flex-end;
        margin-top: 8px;
      }
    `,
  ],
})
export class ConfirmDialogComponent {
  @Input() title = 'Confirm action';
  @Input() message = 'Are you sure you want to continue?';
  @Output() confirmed = new EventEmitter<boolean>();
}

