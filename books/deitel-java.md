# Reference Pack: Deitel & Deitel — *Java: How to Program*

- **Subject:** Object-Oriented Programming in Java (`D2.2`)
- **Standard Notation & Conventions:**
  - PascalCase for classes (`Employee`, `BankAccount`), camelCase for methods/fields (`setBalance`, `getName`), `public static void main(String[] args)`.
  - Five phases of a Java program: Edit (`.java`) -> Compile (`javac` -> `.class`) -> Load (ClassLoader) -> Verify (Bytecode Verifier) -> Execute (JVM Interpreter + JIT).
  - Packages: `package mypack;` as first statement; compile `javac -d . File.java`; run `java mypack.File`.
  - Exceptions: `Throwable` -> `Error` & `Exception` (`IOException` checked vs `RuntimeException` unchecked: `ArithmeticException`, `InputMismatchException`).
  - Generics & Collections: `Box<T>`, `<T extends Number>`, `Iterator<E>` (`hasNext`, `next`, `remove`), `ListIterator<E>`.
- **Standard Figures:** JVM 5-phase pipeline, Stack vs Heap memory diagram, Inheritance hierarchy (Single, Multilevel, Hierarchical, Multiple via `interface`), Exception class hierarchy tree.
