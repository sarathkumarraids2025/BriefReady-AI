# BriefReady AI — Known Limitations

1. **Deterministic NLP vs. Live LLM Mode:** Without `LLM_API_KEY` set in `.env`, the backend uses a transparent rule-based NLP engine rather than a generative LLM. It excels at grounded classification, verbatim quotes, and zero-hallucination safety, but handles deeply nuanced free-form phrasing less flexibly than a live LLM. When an LLM API key IS configured, outputs are probabilistic and still verified by the Assumption Firewall.
2. **Database Fallback:** Local development defaults to SQLite (`briefready_dev.db`). Production deployments should set `DATABASE_URL` to PostgreSQL (with `pgvector` if dense vector embeddings are added).
3. **Image OCR:** Extracting text from uploaded PNG/JPG/WEBP images requires a local Tesseract OCR binary and `pytesseract`. When absent, BriefReady reports the image dimensions and clearly asks the user to install Tesseract or paste text.
4. **Scanned PDFs:** PDFs containing only scanned page images (no embedded text layer) return a helpful notice rather than fake extracted text.
5. **External Research APIs:** Live arXiv and Semantic Scholar queries require outbound internet access and may be rate-limited by those third-party providers.
6. **Single-Workspace MVP:** User authentication, login accounts, and multi-user team collaboration are planned future roadmap features (not yet implemented in this MVP).
7. **Mermaid Rendering:** Architecture, Workflow, and ER diagrams provide a built-in interactive visual card plus copyable Mermaid syntax source code (no unverified external CDN script dependency).
