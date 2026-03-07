## Code Quality Principles

**MUST follow these principles when writing or modifying code:**

| Principle | Rule |
|-----------|------|
| **KISS** | Keep it simple. Choose the simplest solution that works. |
| **YAGNI** | Only implement what is currently needed. No "future-proofing". |
| **DRY** | No copy-paste. Extract repeated logic into reusable functions. |
| **Fail Fast** | Validate early, throw clear errors immediately. |
| **Least Surprise** | No hidden side effects. Code should do what its name suggests. |

**Do NOT:**
- Add code for hypothetical scenarios
- Create abstractions with only one implementation
- Optimize without evidence of performance issues
