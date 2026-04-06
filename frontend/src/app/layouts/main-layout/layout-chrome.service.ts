import { Injectable, signal } from '@angular/core';


@Injectable({ providedIn: 'root' })
export class LayoutChromeService {
  private readonly collapsedStorageKey = 'taskflow_sidebar_collapsed';

  readonly sidebarCollapsed = signal(this.readCollapsedPreference());
  readonly mobileSidebarOpen = signal(false);

  toggleSidebar(): void {
    this.sidebarCollapsed.update((current) => {
      const next = !current;
      this.persistCollapsedPreference(next);
      return next;
    });
  }

  openMobileSidebar(): void {
    this.mobileSidebarOpen.set(true);
  }

  closeMobileSidebar(): void {
    this.mobileSidebarOpen.set(false);
  }

  toggleMobileSidebar(): void {
    this.mobileSidebarOpen.update((current) => !current);
  }

  private readCollapsedPreference(): boolean {
    if (typeof window === 'undefined') {
      return false;
    }
    return window.localStorage.getItem(this.collapsedStorageKey) === 'true';
  }

  private persistCollapsedPreference(value: boolean): void {
    if (typeof window === 'undefined') {
      return;
    }
    window.localStorage.setItem(this.collapsedStorageKey, String(value));
  }
}

