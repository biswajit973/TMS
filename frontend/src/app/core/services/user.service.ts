import { Injectable, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

import { User } from '../models/user.model';
import { ApiService } from './api.service';


@Injectable({ providedIn: 'root' })
export class UserService {
  private readonly userState = signal<User | null>(null);
  readonly currentUser = this.userState.asReadonly();

  constructor(private readonly api: ApiService) {}

  loadMe(): Observable<User> {
    return this.api.get<User>('/auth/me/').pipe(tap((user) => this.userState.set(user)));
  }

  setCurrentUser(user: User | null): void {
    this.userState.set(user);
  }
}

