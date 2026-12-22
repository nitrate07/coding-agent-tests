# Notebook

- `api/` is a Node + TypeScript REST API with an in-memory store, `web/` is a static client. `Note` is defined in both; keep them the same.
- Type check: `cd api && npm run typecheck`
- The store must never return an object it still holds. A shallow copy is enough only while `Note` is flat. If `Note` gets a nested object or array, copy that too, everywhere the store returns a note.
- Notes are lost when the API restarts. That is intended for now.
