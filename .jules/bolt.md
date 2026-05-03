## 2026-05-02 - React Filtering Optimization
**Learning:** O(n) filtering operations during typing are a common performance trap in React apps, especially when string allocations/manipulations like `toLowerCase()` are done inside the loop.
**Action:** When filtering lists in React based on input, always memoize with `useMemo`, short-circuit empty filters, and hoist any constant per-render operations (like input string formatting) out of the loop.
