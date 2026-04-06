import { HttpClient } from '@angular/common/http';
import { Injectable, Signal, inject } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, map, switchMap, tap, throwError } from 'rxjs';

import { User } from '../models/user.model';
import { UserService } from './user.service';


export interface TokenResponse {
  access: string;
  refresh?: string;
}


@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);
  private readonly userService = inject(UserService);
  private readonly baseUrl = '/api/v1/auth';
  private readonly accessTokenKey = 'taskflow_access';
  private readonly refreshTokenKey = 'taskflow_refresh';

  register(payload: {
    username: string;
    email: string;
    password: string;
    first_name: string;
    last_name: string;
  }): Observable<User> {
    return this.http.post<User>(`${this.baseUrl}/register/`, payload);
  }

  login(email: string, password: string): Observable<TokenResponse> {
    return this.http.post<TokenResponse>(`${this.baseUrl}/login/`, { email, password }).pipe(
      tap((tokens) => this.storeTokens(tokens)),
      switchMap((tokens) => this.userService.loadMe().pipe(map(() => tokens))),
    );
  }

  logout(): void {
    localStorage.removeItem(this.accessTokenKey);
    localStorage.removeItem(this.refreshTokenKey);
    this.userService.setCurrentUser(null);
    void this.router.navigateByUrl('/login');
  }

  getAccessToken(): string | null {
    return localStorage.getItem(this.accessTokenKey);
  }

  getRefreshToken(): string | null {
    return localStorage.getItem(this.refreshTokenKey);
  }

  refreshToken(): Observable<TokenResponse> {
    const refresh = this.getRefreshToken();
    if (!refresh) {
      this.logout();
      return throwError(() => new Error('Missing refresh token'));
    }

    return this.http.post<TokenResponse>(`${this.baseUrl}/refresh/`, { refresh }).pipe(
      tap((tokens) => this.storeTokens({ access: tokens.access, refresh })),
    );
  }

  isAuthenticated(): boolean {
    return Boolean(this.getAccessToken());
  }

  currentUser(): Signal<User | null> {
    return this.userService.currentUser;
  }

  private storeTokens(tokens: TokenResponse): void {
    localStorage.setItem(this.accessTokenKey, tokens.access);
    if (tokens.refresh) {
      localStorage.setItem(this.refreshTokenKey, tokens.refresh);
    }
  }
}

