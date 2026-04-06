import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { AuthService } from '../../../core/services/auth.service';
import { AvatarComponent } from '../../../shared/components/avatar/avatar.component';
import { LayoutChromeService } from '../layout-chrome.service';


@Component({
  selector: 'app-topbar',
  standalone: true,
  imports: [CommonModule, RouterLink, AvatarComponent],
  templateUrl: './topbar.component.html',
  styleUrl: './topbar.component.scss',
})
export class TopbarComponent {
  private readonly auth = inject(AuthService);
  readonly chrome = inject(LayoutChromeService);
  readonly currentUser = this.auth.currentUser();

  logout(): void {
    this.auth.logout();
  }

  toggleNavigation(): void {
    if (typeof window !== 'undefined' && window.innerWidth <= 1024) {
      this.chrome.toggleMobileSidebar();
      return;
    }
    this.chrome.toggleSidebar();
  }
}
