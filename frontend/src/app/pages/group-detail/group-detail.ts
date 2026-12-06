import { CurrencyPipe, DatePipe } from '@angular/common';
import { Component, OnInit, computed, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Api, Balances, Expense, Group } from '../../services/api';

@Component({
  imports: [FormsModule, RouterLink, CurrencyPipe, DatePipe],
  selector: 'app-group-detail',
  styleUrl: './group-detail.css',
  templateUrl: './group-detail.html',
})
export class GroupDetail implements OnInit {
  private api = inject(Api);

  id = input.required<string>();
  group = signal<Group | null>(null);
  expenses = signal<Expense[]>([]);
  balances = signal<Balances | null>(null);
  error = signal('');

  names = computed(() => new Map(this.group()?.members.map((m) => [m.id, m.username]) ?? []));

  newMember = '';
  description = '';
  amount: number | null = null;
  paidBy: number | null = null;
  participants = new Set<number>();

  ngOnInit(): void {
    this.api.group(+this.id()).subscribe((group) => {
      this.group.set(group);
      this.participants = new Set(group.members.map((m) => m.id));
    });
    this.reload();
  }

  reload(): void {
    this.api.expenses(+this.id()).subscribe((expenses) => this.expenses.set(expenses));
    this.api.balances(+this.id()).subscribe((balances) => this.balances.set(balances));
  }

  toggle(userId: number): void {
    if (this.participants.has(userId)) {
      this.participants.delete(userId);
    } else {
      this.participants.add(userId);
    }
  }

  addMember(): void {
    this.error.set('');
    this.api.addMember(+this.id(), this.newMember.trim()).subscribe({
      next: (group) => {
        this.group.set(group);
        this.participants.add(group.members[group.members.length - 1].id);
        this.newMember = '';
      },
      error: () => this.error.set(`No user called "${this.newMember}"`),
    });
  }

  addExpense(): void {
    this.error.set('');
    if (!this.description || !this.amount || !this.paidBy || this.participants.size === 0) {
      this.error.set('Fill in description, amount, who paid and who shares it');
      return;
    }
    const expense = {
      description: this.description,
      amount: this.amount,
      paid_by: this.paidBy,
      participants: [...this.participants],
    };
    this.api.addExpense(+this.id(), expense).subscribe({
      next: () => {
        this.description = '';
        this.amount = null;
        this.reload();
      },
      error: (err) => this.error.set(JSON.stringify(err.error)),
    });
  }
}
