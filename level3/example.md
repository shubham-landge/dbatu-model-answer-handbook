Example of the Level 3 layout that tools/level3_to_pdf.py reads (format sample, not a real answer script).

### SCRIPT 1 — Topper, S1 Guide-book point-wise

> **Format sample — not an official DBATU paper**
> **Subject Code & Name:** DEMO - DATA STRUCTURES
> **Label:** Model Answer – Practice Copy

**Q.1) 1)** – (b) Queue

**Q.1) 2)** – (c) O(log n)

**Q.2 A) What is a stack? Explain push and pop.**

**Ans:**

Definition: A **stack** is a linear data structure in which insertion and deletion take place at one end, called TOP (LIFO).

```svg
<svg viewBox="0 0 300 150" xmlns="http://www.w3.org/2000/svg">
  <rect x="110" y="20" width="80" height="25" fill="#fff" stroke="#000"/><text x="150" y="37" font-size="12" text-anchor="middle">30</text>
  <rect x="110" y="45" width="80" height="25" fill="#fff" stroke="#000"/><text x="150" y="62" font-size="12" text-anchor="middle">20</text>
  <rect x="110" y="70" width="80" height="25" fill="#fff" stroke="#000"/><text x="150" y="87" font-size="12" text-anchor="middle">10</text>
  <text x="200" y="37" font-size="11">← TOP = 2</text>
  <text x="150" y="130" font-size="12" text-anchor="middle" font-weight="bold">Fig. 2.1 Array stack</text>
</svg>
```

1. **push(x):** if TOP = MAX − 1 report overflow, else TOP = TOP + 1 and store x.
2. **pop():** if TOP = −1 report underflow, else return the item at TOP and decrease TOP.

**Q.2 B) Write the time complexity of push and pop.**

Both are O(1), because each changes only TOP and one array cell.
