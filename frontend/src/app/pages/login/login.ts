import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { switchMap } from 'rxjs';
import { Api } from '../../services/api';

@Component({
  imports: [FormsModule],
  selector: 'app-login',
  styleUrl: './login.css',
  templateUrl: './login.html',
})
export class Login {
  private api = inject(Api);
  private router = inject(Router);

  username = '';
  password = '';
  registering = signal(false);
  error = signal('');

  submit(): void {
    this.error.set('');
    const login$ = this.registering()
      ? this.api
          .register(this.username, this.password)
          .pipe(switchMap(() => this.api.login(this.username, this.password)))
      : this.api.login(this.username, this.password);

    login$.subscribe({
      next: () => this.router.navigate(['/groups']),
      error: (err) => {
        const body = err.error ?? {};
        this.error.set(body.password?.[0] ?? body.username?.[0] ?? 'Wrong username or password');
      },
    });
  }
}
