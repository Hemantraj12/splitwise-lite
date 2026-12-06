import { inject } from '@angular/core';
import { CanActivateFn, Router, Routes } from '@angular/router';
import { GroupDetail } from './pages/group-detail/group-detail';
import { Groups } from './pages/groups/groups';
import { Login } from './pages/login/login';
import { Api } from './services/api';

const loggedIn: CanActivateFn = () =>
  inject(Api).loggedIn() || inject(Router).createUrlTree(['/login']);

export const routes: Routes = [
  { path: 'login', component: Login },
  { path: 'groups', component: Groups, canActivate: [loggedIn] },
  { path: 'groups/:id', component: GroupDetail, canActivate: [loggedIn] },
  { path: '', pathMatch: 'full', redirectTo: 'groups' },
  { path: '**', redirectTo: 'groups' },
];
