import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';


@Component({
  selector: 'app-stats-cards',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="stats-grid">
      <article class="app-card stat-card" *ngFor="let item of cards">
        <span>{{ item.label }}</span>
        <strong>{{ item.value }}</strong>
      </article>
    </section>
  `,
  styles: [
    `
      .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
        gap: 16px;
      }

      .stat-card {
        display: grid;
        gap: 6px;
        padding: 20px;
      }

      .stat-card span {
        color: var(--color-text-secondary);
        font-size: 0.88rem;
      }

      .stat-card strong {
        font-size: 2rem;
      }

      @media (max-width: 540px) {
        .stats-grid {
          grid-template-columns: 1fr;
        }
      }
    `,
  ],
})
export class StatsCardsComponent {
  @Input() cards: Array<{ label: string; value: number }> = [];
}
