import { HttpClient, HttpInterceptorFn } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

export interface User {
  id: number;
  username: string;
}

export interface Group {
  id: number;
  name: string;
  members: User[];
}

export interface Expense {
  id: number;
  description: string;
  amount: string;
  paid_by: number;
  participants: number[];
  created_at: string;
}

export interface NewExpense {
  description: string;
  amount: number;
  paid_by: number;
  participants: number[];
}

export interface Balances {
  balances: { user: string; amount: string }[];
  settlements: { from: string; to: string; amount: string }[];
}

const TOKEN_KEY = 'token';

@Injectable({ providedIn: 'root' })
export class Api {
  private http = inject(HttpClient);
  private baseUrl = '/api';

  readonly loggedIn = signal(!!localStorage.getItem(TOKEN_KEY));

  login(username: string, password: string): Observable<{ token: string }> {
    return this.http
      .post<{ token: string }>(`${this.baseUrl}/auth/login/`, { username, password })
      .pipe(
        tap(({ token }) => {
          localStorage.setItem(TOKEN_KEY, token);
          this.loggedIn.set(true);
        }),
      );
  }

  register(username: string, password: string): Observable<User> {
    return this.http.post<User>(`${this.baseUrl}/auth/register/`, { username, password });
  }

  logout(): void {
    localStorage.removeItem(TOKEN_KEY);
    this.loggedIn.set(false);
  }

  groups(): Observable<Group[]> {
    return this.http.get<Group[]>(`${this.baseUrl}/groups/`);
  }

  group(id: number): Observable<Group> {
    return this.http.get<Group>(`${this.baseUrl}/groups/${id}/`);
  }

  createGroup(name: string): Observable<Group> {
    return this.http.post<Group>(`${this.baseUrl}/groups/`, { name });
  }

  addMember(groupId: number, username: string): Observable<Group> {
    return this.http.post<Group>(`${this.baseUrl}/groups/${groupId}/members/`, { username });
  }

  expenses(groupId: number): Observable<Expense[]> {
    return this.http.get<Expense[]>(`${this.baseUrl}/groups/${groupId}/expenses/`);
  }

  addExpense(groupId: number, expense: NewExpense): Observable<Expense> {
    return this.http.post<Expense>(`${this.baseUrl}/groups/${groupId}/expenses/`, expense);
  }

  balances(groupId: number): Observable<Balances> {
    return this.http.get<Balances>(`${this.baseUrl}/groups/${groupId}/balances/`);
  }
}

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = localStorage.getItem(TOKEN_KEY);
  return next(token ? req.clone({ setHeaders: { Authorization: `Token ${token}` } }) : req);
};
