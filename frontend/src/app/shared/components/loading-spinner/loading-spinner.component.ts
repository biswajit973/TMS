import { Component, Input } from '@angular/core';


@Component({
  selector: 'app-loading-spinner',
  standalone: true,
  template: `<div class="spinner" [class.inline]="inline"></div>`,
  styles: [
    `
      .spinner {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        border: 3px solid rgba(79, 70, 229, 0.15);
        border-top-color: var(--color-accent);
        animation: spin 0.8s linear infinite;
        margin: 32px auto;
      }

      .spinner.inline {
        width: 18px;
        height: 18px;
        margin: 0;
      }

      @keyframes spin {
        to {
          transform: rotate(360deg);
        }
      }
    `,
  ],
})
export class LoadingSpinnerComponent {
  @Input() inline = false;
}

