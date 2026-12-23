The standalone analysis CLI is independent of Codex. Inspect configuration without a network call:

```powershell
& 'D:\CiticSearch\.venv\Scripts\docsearch.exe' providers list
& 'D:\CiticSearch\.venv\Scripts\docsearch.exe' analyze '供应商风险' --provider external --mode keyword --dry-run
```

The preview contains citations, a conservative input-token ceiling, output limit and optional
price estimate. It uploads nothing. Evidence is selected from current indexed content only;
metadata-only or stale sources cannot be used. Oversized packages fail instead of dropping
passages silently. If a question is too broad, narrow it before requesting authorization.

After explicit authorization and configuration opt-in:

```powershell
& 'D:\CiticSearch\.venv\Scripts\docsearch.exe' analyze '供应商风险' --provider external --mode keyword --confirm-upload
```

Credentials are environment variables; never read or print them. Provider adapters own HTTP
details and cannot access the index. Do not add provider-specific reasoning logic to this skill.
Check the returned evidence IDs and original locations. `citations_valid` verifies ID membership,
not that the answer's reasoning is correct. State insufficient evidence and conflicts plainly.
API errors never trigger automatic retries, fallback providers, or another paid request.
