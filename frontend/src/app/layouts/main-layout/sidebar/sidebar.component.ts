import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

import { AuthService } from '../../../core/services/auth.service';
import { LayoutChromeService } from '../layout-chrome.service';


@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './sidebar.component.html',
  styleUrl: './sidebar.component.scss',
})
export class SidebarComponent {
  readonly currentUser = inject(AuthService).currentUser();
  readonly chrome = inject(LayoutChromeService);

  readonly primaryLinks = [
    { path: '/dashboard', label: 'Dashboard', tag: 'DB' },
    { path: '/projects', label: 'Projects', tag: 'PJ' },
    { path: '/help', label: 'Help', tag: 'HP' },
  ];

  readonly adminLinks = [
    { path: '/admin/users', label: 'Users', tag: 'US' },
    { path: '/admin/activity', label: 'Activity', tag: 'AC' },
  ];
}
