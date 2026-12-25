# Conceptual Inventory & Warehouse Modeling Patterns

Domain-modeling blueprint for building or refactoring Inventory, WMS, UoM conversions, reservations, and Accounting ACL handoffs.

---

## 1. Core Domain Aggregates & Value Objects

```text
[Product / SKU] (Knowledge Level: Base UoM, Conversion Ratios, Tracking Policy)
       │
       ▼
[StockItem / Balance] (Warehouse + Bin + Optional Lot/Serial)
       │  (Derived from append-only StockMovements; enforces Available >= 0)
       ├──► [StockMovement] (Immutable Entry: +Receipt / -Issue / ±Adjustment, Dual Time Record)
       └──► [StockReservation] (Holds Qty for SalesOrder / WorkOrder with TTL / Release)
```

- **`Quantity` & `ConversionRatio` (Fowler)**: Always pair numeric quantities with explicit `UnitOfMeasure` (`Piece`, `Box=12 Piece`, `Pallet=480 Piece`). Store ledger movements in the SKU's **Base UoM** so rollforwards never mix boxes with pieces.
- **Append-Only `StockMovement`**: Like accounting journal entries, posted stock movements are **immutable**. Correct wrong receipts/issues via a **Reversing Movement** + **Corrected Movement**, recording both `occurredAt` (physical movement time) and `recordedAt` (system timestamp).
- **`CostLayer` (for FIFO / Lot Costing)**: Tracks `(receiptMovementId, remainingQty, landedUnitCostMinor)` depleted in FIFO/FEFO order on issue.

---

## 2. Clean Cross-Domain Integration (ACL)

- **Sales → Inventory**: `SalesOrderConfirmed` creates a `StockReservation` (reducing `Available`, leaving `On-Hand` untouched); `ShipmentDispatched` consumes the reservation and writes an outbound `StockMovement`.
- **Procurement → Inventory**: `PurchaseOrder` receipt creates an inbound `GRN` `StockMovement` (feeding 3-Way Match).
- **Inventory → Accounting ACL**: Inventory **never** writes directly to GL tables. It emits idempotent events (`GoodsReceived`, `SalesOrderShipped`, `StockCountAdjusted`, `InventoryWrittenDownToNrv`) carrying integer minor-unit landed costs so Accounting's ACL posts balanced `Inventory` / `GRN Clearing` / `COGS` / `Shrinkage` entries.
