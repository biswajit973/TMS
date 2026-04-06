import { inject } from '@angular/core';
import { ActivatedRouteSnapshot, CanActivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';

import { AuthService } from '../services/auth.service';
import { UserService } from '../services/user.service';


export const roleGuard: CanActivateFn = (route: ActivatedRouteSnapshot) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  const userService = inject(UserService);
  const requiredRole = route.data['role'];
  const user = auth.currentUser()();

  if (user?.role === requiredRole) {
    return true;
  }

  if (!auth.isAuthenticated()) {
    return router.createUrlTree(['/login']);
  }

  return userService.loadMe().pipe(
    map((loadedUser) =>
      loadedUser.role === requiredRole ? true : router.createUrlTree(['/dashboard']),
    ),
    catchError(() => of(router.createUrlTree(['/login']))),
  );
};
