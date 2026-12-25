# Conceptual Accounting & Domain Modeling Patterns (Fowler)

Reusable object-modeling patterns from Martin Fowler's *Analysis Patterns*, bridging accounting principles with clean software architecture.

---

## 1. Knowledge Level vs. Operational Level

- **Operational Level**: Day-to-day financial facts (`Account`, `Entry`, `Transaction`, `Measurement`, `Accountability`).
- **Knowledge Level**: Policies, classifications, and rules governing the operational level (`AccountType`, `PostingRule`, `AccountingPractice`, `AccountabilityType`).
  - *Benefit*: Tax rates, posting rules, and organizational policies evolve via configuration without rewriting core ledger code.

---

## 2. Core Cross-Domain Building Blocks

- **`Party` & `Accountability`**: Abstract supertype for `Person` and `Organization`, linked by typed `Accountability` relationships with validity periods (`TimePeriod`) and persistent organizational seats (`Post`).
- **`Quantity` & `Conversion Ratio`**: Immutable `(amount, Unit)` pairs (or integer minor units + ISO 4217 currency) with explicit conversion ratios—never bare numbers.
- **`Dual Time Record`**: Always distinguish **when it occurred** (`whenOccurred` / effective business date) from **when it was booked** (`whenRecorded` / audit timestamp).
- **`Identification Scheme`**: Separate internal IDs from external business identifiers (`TaxID`, `SKU`, `InvoiceNo`).

---

## 3. Ledger Structure: Account, Entry, Transaction

```text
[Account] 1 ────── * [Entry] * ────── 1 [Transaction]
   ▲                                         │
   ├── [Detail / Posting Account]            │ (Invariant: sum(Entries) == 0)
   ├── [Summary Account] (rolls up children) │
   └── [Memo Account] (statistical/tracking) │
                                             ▼
                                     [Posting Rule] ◄── (Knowledge Level)
```

- **`Account`**: Holds a balance derived from its `Entry` items.
- **`Entry`**: Immutable record of a `Quantity` added to or subtracted from an `Account` with a `Dual Time Record`.
- **`Transaction`**: Groups two or more `Entry` records and enforces the **Zero-Sum invariant** ($\sum \text{Entries} = 0$).
- **`Summary Account`**: Aggregates child accounts; never receives direct postings.
- **`Memo Account`**: Tracks statistical or off-ledger operational metrics without affecting the financial balance sheet.

---

## 4. Posting Rules & Accounting Practice

1. **Event / Source Entry Occurs** (e.g., invoice issued, goods received, payroll run).
2. **`PostingRule` Fires**: Evaluates conditions, calculates derived amounts (e.g., VAT, COGS), and emits balanced `Entry` lines into target accounts inside a `Transaction`.
3. **Traceability (`Sources of an Entry`)**: Every generated `Entry` links back to its originating `PostingRule` and source business document for full auditability.
4. **`AccountingPractice`**: Versions sets of `PostingRules` by effective date so historical periods remain reproducible when policies or tax rates change.
