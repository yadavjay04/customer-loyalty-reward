# Assumptions
- Every product box has a unique code; demo codes BOX-0001 through BOX-0030 are seeded.
- Each code earns 10 points.
- Customers register and sign in to redeem.
- A code is globally one-use; conditional database update prevents reuse/race.
- Reward claims deduct points but are simulated and do not issue real vouchers.
- Admin can monitor customers, balances, and code status.
- SQLite and basic demo admin are suitable for this classroom prototype only.
- Production requires stronger security, verification, auditing, and managed database.
