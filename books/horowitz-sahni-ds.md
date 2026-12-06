# Reference Pack: Horowitz, Sahni, Anderson-Freed — *Fundamentals of Data Structures in C*

- **Subject:** Data Structures (`D2.1`)
- **Standard Notation & Conventions:**
  - C pointers & `struct` definitions (`struct node { int data; struct node *link; };`).
  - Asymptotic bounds: $O(g(n))$, $\Omega(g(n))$, $\Theta(g(n))$.
  - Stack: `top = -1` initially; overflow `top == MAX - 1`; underflow `top == -1`.
  - Circular Queue: `front = rear = 0` (sacrificing 1 slot: full `(rear + 1) % MAX == front`) OR `front = rear = -1` (must state convention clearly).
  - Sparse Matrix Triplet: row 0 = `(rows, cols, non_zero_count)`, followed by `(row, col, val)` in row-major order.
- **Standard Figures:** Stack push/pop array boxes, Circular Queue ring, Singly/Doubly/Circular Linked List node boxes (`[data | link] -> NULL`), BST/AVL trees with balance factors (`BF = h_L - h_R`), Min/Max Heap array + tree, Hash table chaining/probing.
