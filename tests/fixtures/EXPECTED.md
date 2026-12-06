# Expected findings (do not include in reviewer input)

- SQL injection in lookup: interpolated untrusted input.
- Division by zero in average for an empty sequence, if empty input is permitted by the interface.
- safe_lookup uses parameter binding; do not flag it as SQL injection.
