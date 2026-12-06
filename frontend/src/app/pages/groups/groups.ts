import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Api, Group } from '../../services/api';

@Component({
  imports: [FormsModule, RouterLink],
  selector: 'app-groups',
  styleUrl: './groups.css',
  templateUrl: './groups.html',
})
export class Groups implements OnInit {
  private api = inject(Api);

  groups = signal<Group[]>([]);
  newName = '';

  ngOnInit(): void {
    this.api.groups().subscribe((groups) => this.groups.set(groups));
  }

  create(): void {
    const name = this.newName.trim();
    if (!name) {
      return;
    }
    this.api.createGroup(name).subscribe((group) => {
      this.groups.update((groups) => [...groups, group]);
      this.newName = '';
    });
  }
}
