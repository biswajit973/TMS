import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, switchMap, throwError } from 'rxjs';

import { AuthService } from '../services/auth.service';


export const authInterceptor: HttpInterceptorFn = (request, next) => {
  const auth = inject(AuthService);
  const access = auth.getAccessToken();
  const isAuthEndpoint = request.url.includes('/auth/login/') || request.url.includes('/auth/register/');
  const isRefreshEndpoint = request.url.includes('/auth/refresh/');

  const authenticatedRequest =
    access && !isAuthEndpoint && !isRefreshEndpoint
      ? request.clone({
          setHeaders: { Authorization: `Bearer ${access}` },
        })
      : request;

  return next(authenticatedRequest).pipe(
    catchError((error: HttpErrorResponse) => {
      if (error.status !== 401 || isRefreshEndpoint || isAuthEndpoint) {
        return throwError(() => error);
      }

      return auth.refreshToken().pipe(
        switchMap((tokens) =>
          next(
            request.clone({
              setHeaders: { Authorization: `Bearer ${tokens.access}` },
            }),
          ),
        ),
        catchError((refreshError) => {
          auth.logout();
          return throwError(() => refreshError);
        }),
      );
    }),
  );
};

