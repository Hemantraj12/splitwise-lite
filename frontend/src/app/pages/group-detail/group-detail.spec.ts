import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { GroupDetail } from './group-detail';

describe('GroupDetail', () => {
  let http: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [GroupDetail],
      providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
  });

  function render() {
    const fixture = TestBed.createComponent(GroupDetail);
    fixture.componentRef.setInput('id', '1');
    fixture.detectChanges();
    http.expectOne('/api/groups/1/').flush({
      id: 1,
      name: 'Flat 4B',
      members: [
        { id: 1, username: 'anna' },
        { id: 2, username: 'bob' },
      ],
    });
    http
      .expectOne('/api/groups/1/expenses/')
      .flush([
        {
          id: 5,
          description: 'Pizza',
          amount: '24.00',
          paid_by: 1,
          participants: [1, 2],
          created_at: '2026-12-01T18:00:00Z',
        },
      ]);
    http.expectOne('/api/groups/1/balances/').flush({
      balances: [],
      settlements: [{ from: 'bob', to: 'anna', amount: '12.00' }],
    });
    fixture.detectChanges();
    return fixture;
  }

  it('shows group, expenses and who owes whom', () => {
    const text = (render().nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Flat 4B');
    expect(text).toContain('Pizza');
    expect(text).toContain('anna paid');
    expect(text).toMatch(/bob\s+pays\s+anna/);
  });

  it('selects all members for splitting by default', () => {
    const component = render().componentInstance;
    expect([...component.participants]).toEqual([1, 2]);
  });

  it('does not send an incomplete expense', () => {
    const component = render().componentInstance;
    component.addExpense();
    http.expectNone('/api/groups/1/expenses/');
    expect(component.error()).toContain('Fill in');
  });

  it('posts a new expense and reloads', () => {
    const component = render().componentInstance;
    component.description = 'Taxi';
    component.amount = 30;
    component.paidBy = 2;
    component.addExpense();

    const req = http.expectOne((r) => r.method === 'POST' && r.url === '/api/groups/1/expenses/');
    expect(req.request.body).toEqual({
      description: 'Taxi',
      amount: 30,
      paid_by: 2,
      participants: [1, 2],
    });
    req.flush({});
    http.expectOne('/api/groups/1/expenses/').flush([]);
    http.expectOne('/api/groups/1/balances/').flush({ balances: [], settlements: [] });
  });
});
