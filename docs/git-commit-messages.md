# Git commit messages (AR-DermX)

Guidelines for clear, conventional commits that read well in history and in tooling.

---

## Workflow with the assistant

When you intend to push and write something like “I want to git push”, ask for a suggested commit message. The reply should follow this document (50/72, imperative mood, Conventional Commits, with a body when the change is not obvious).

---

## The 50/72 rule

- **Subject line:** aim for **50 characters or fewer** (hard wrap if needed).
- **Body:** wrap lines at **72 characters**. Leave **one blank line** between subject and body.

Example shape:

```
feat: Add JWT refresh token rotation

Refresh tokens are single-use and rotated on each refresh
response. Aligns expiry handling with the auth service.
```

---

## Imperative mood

Write the subject as a **command**, not past tense:

| Prefer | Avoid |
|--------|-------|
| Add user authentication | Added user authentication |
| Fix segmentation mask alignment | Fixed segmentation mask alignment |

---

## Conventional Commits (prefix)

Use a **type** prefix plus optional **scope** in parentheses, then **`:`** and a space, then the subject:

```
<type>[optional scope]: <subject>

[optional body]
```

Common types:

| Prefix | Meaning |
|--------|---------|
| `feat` | New user-visible behavior or capability |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `refactor` | Code change that is not a feat or fix (structure, readability, etc.) |

Other types you may use when they fit:

- `chore`: maintenance (deps, config, tooling) without product behavior change
- `style`: formatting only (no logic change)
- `test`: tests only
- `perf`: performance improvement

**Breaking changes:** append `!` after the type or scope, or describe in the body under a `BREAKING CHANGE:` footer (see [Conventional Commits](https://www.conventionalcommits.org/)).

Examples:

```
fix(api): Return 422 for invalid scan payload

docs: Document Docker backend startup in docker-instruction

refactor(ml): Extract classifier constants to shared module
```

---

## Checklist before `git push`

1. Subject is imperative and under ~50 characters.
2. Body (if any) wraps at 72 columns.
3. Type matches the dominant change (`feat` / `fix` / `docs` / `refactor`, etc.).
4. Scope is optional but helps when multiple areas exist (`api`, `ml`, `unity`, etc.).

---

## References

- [Conventional Commits](https://www.conventionalcommits.org/)
- Common practice: ~50-character subjects and ~72-column body wraps (e.g. git and kernel mailing list conventions)
