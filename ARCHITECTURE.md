# Architecture

Stack: Flask (Python routes), SQLite (relational data), Jinja HTML templates and CSS. Werkzeug hashes passwords.

Data entities: Customer(id, name, email, password hash, points); Code(id, code, points, customer, redemption timestamp); Reward(id, title, cost, description).

```mermaid
erDiagram
 CUSTOMER ||--o{ CODE : redeems
 CUSTOMER { int id string name string email int points }
 CODE { int id string code int points int customer datetime used_at }
 REWARD { int id string title int cost string description }
```

Flow: register/login -> submit product code -> server checks and marks code used -> adds points -> customer can claim simulated rewards. Admin views stats, customers, and codes.

Limitations: educational prototype; add CSRF, rate limits, verified accounts, secure admin, HTTPS, audit logging and backups for production.
