# 🤝 Contributing

How to make a change and get it merged.

**On this page**

1. [Workflow](#1-workflow)
2. [Where to make changes](#2-where-to-make-changes)
3. [Code style](#3-code-style)
4. [Pull request checklist](#4-pull-request-checklist)

---

## 1. Workflow

```mermaid
flowchart LR
    A["git pull"] --> B["Create branch"]
    B --> C["Change code"]
    C --> D["Run checks"]
    D --> E["Commit and push"]
    E --> F["Open pull request"]
    F --> G["CI green"]
    G --> H["Merge"]
```

```bash
# 1. Start from the latest main
git checkout main
git pull

# 2. Create a branch
git checkout -b fix/short-description

# 3. Make your change, then run the checks
cd backend && python manage.py test api && python manage.py check
cd ../frontend && npm run typecheck && npm run build

# 4. Commit and push
git add .
git commit -m "Explain what changed and why"
git push -u origin fix/short-description
```

Then open a pull request on GitHub. CI runs automatically.

**Branch name prefixes**

| Prefix | Use for |
|---|---|
| `fix/` | Bug fixes |
| `feat/` | New features |
| `docs/` | Documentation only |
| `refactor/` | Code changes that do not change behaviour |

---

## 2. Where to make changes

| I want to change... | Edit | Then update |
|---|---|---|
| A risk threshold or load rule | `backend/api/domain/risk.py` | `test_risk.py`, [Risk model](../reference/risk-model.md) |
| The ranking order | `backend/api/services/trip_analysis.py` | `test_recommendation.py`, [Risk model](../reference/risk-model.md) |
| How checkpoints or arrival times work | `backend/api/services/route_analysis.py` | `test_trip_analysis.py` |
| A data provider | `backend/api/providers/` | The matching test file |
| Request validation | `backend/api/serializers.py` | `test_serializers.py`, [API reference](../reference/api.md) |
| The form or route cards | `frontend/src/features/trips/` | |
| The map or heatmap | `frontend/src/features/map/` | |

The full code map is in [Architecture](../reference/architecture.md#code-map).

---

## 3. Code style

- **Backend:** keep `api/domain/` free of network calls and Django imports. Put external calls in `api/providers/`.
- **Frontend:** keep feature code inside `src/features/<feature>/`. Shared helpers go in `src/hooks/` or `src/lib/`.
- **Tests:** every bug fix gets a test that would have caught it.
- **Errors:** raise `ValueError` for user mistakes (becomes `400`) and `ProviderError` for data service failures (becomes `502`).

---

## 4. Pull request checklist

- [ ] Backend tests pass: `python manage.py test api`
- [ ] Django check passes: `python manage.py check`
- [ ] Frontend type check passes: `npm run typecheck`
- [ ] Frontend builds: `npm run build`
- [ ] New behaviour has tests
- [ ] Docs updated if behaviour, inputs or outputs changed
- [ ] The description explains **what** changed and **why**

---

[← Troubleshooting](troubleshooting.md) · [Documentation home](../README.md)
