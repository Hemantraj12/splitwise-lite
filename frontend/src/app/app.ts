import { Component, inject } from '@angular/core';
import { Router, RouterLink, RouterOutlet } from '@angular/router';
import { Api } from './services/api';

@Component({
  imports: [RouterOutlet, RouterLink],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  protected api = inject(Api);
  private router = inject(Router);

  logout(): void {
    this.api.logout();
    this.router.navigate(['/login']);
  }
}
