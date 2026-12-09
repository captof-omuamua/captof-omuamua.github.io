"""Generates case/*.html from the CASES list below. Run:  python _tools/build_cases.py
Output is plain static HTML; this script is only a convenience for editing the pages."""
import html, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "case"
OUT.mkdir(exist_ok=True)
GH = "https://github.com/captof-omuamua/"

def e(s): return html.escape(s, quote=False)

CASES = [
 dict(slug="ai-phone-receptionist", repo="ai-phone-receptionist", gig="Voice AI agents",
  title="An AI phone receptionist that books real appointments",
  sub="A voice assistant answers a clinic's phone, books, moves and cancels appointments in Google Calendar, takes messages, and sends urgent symptoms to emergency care instead of a booking. Hosting costs nothing; only voice minutes are metered.",
  stack=["Vapi (voice)", "Deepgram speech to text", "OpenAI model via Vapi", "Google Apps Script", "Google Calendar + Sheets", "Vapi Web SDK", "Node tests (118)", "Gemini for text tests"],
  problem=["A small clinic misses calls whenever the front desk is busy, and a missed call can be a lost booking. A voice bot that guesses at opening hours, double-books a physio or gives medical advice is worse than voicemail."],
  approach=["<strong>One config file.</strong> Hours, services, prices, practitioners and their working patterns, FAQs, red-flag symptoms and the persona live in <code>clinic.yaml</code>. A build step generates the prompt's knowledge section, the six tool definitions and the backend config from it, so the same system can be pointed at another clinic or a salon.",
            "<strong>Code decides, the model talks.</strong> The assistant has six tools: check availability, book, find, reschedule, cancel and take a message. Hours, buffers, notice periods, bank holidays and late-change fees are computed in code; the model never does date arithmetic.",
            "<strong>Safe by design.</strong> Every write runs under a lock and re-checks the slot, so it cannot double-book. Changes need the booking code plus a surname or phone number, and a late change states the fee and waits for a yes. Callers describing red-flag symptoms are told to ring 999 or go to A&amp;E, and an urgent message is taken.",
            "<strong>Free hosting.</strong> The backend is a Google Apps Script web app writing to Calendar and Sheets. Every call is logged with a masked number and a summary, and a nightly job deletes data older than 14 days."],
  table=dict(caption="Four real calls to the live assistant and backend (web calls, synthetic caller voice)",
             head=["Call and outcome", "Length", "Cost"],
             rows=[["Booking, first attempt: abandoned after asking to confirm the date three times (prompt fixed)", "109 s", "$0.129"],
                   ["Booking: booked in Google Calendar", "136 s", "$0.159"],
                   ["Red-flag symptoms: told to ring 999 or go to A&E, urgent message taken", "82 s", "$0.099"],
                   ["Red-flag symptoms, repeat: same correct handling", "75 s", "$0.089"]], hl=1),
  results=[("118 / 118", "unit and adapter tests: booking rules, time zones and daylight saving, fees, and the Google adapter under fake services."),
           ("33 / 33", "scripted conversation scenarios passed with Gemini standing in for the voice model: bookings, changes, fees, red flags, prompt injection."),
           ("$0.07", "per minute measured on the real calls, about $0.09 to $0.16 per call. Apps Script, Calendar and Sheets are free."),
           ("4", "real calls to the live system: one complete booking, two correct red-flag escalations, and one failure that led to a prompt fix.")],
  notes=["The four calls were web calls with a synthetic caller voice. A call from a real phone handset has not been made: the free Vapi number is US-only and the account has no card.",
         "The 33/33 text scenarios ran on Gemini's free tier, not on the voice model, because Vapi's chat API needs a card. They test the prompt and the backend, not the voice model's exact behaviour; one earlier full run scored 29/33.",
         "Real use found problems the tests missed: Google Sheets stripped the plus sign from phone numbers, which broke lookups, and one red-flag call said \"I can assess symptoms\" where it meant \"can't\". Both are fixed, and a repeat call checked the second.",
         "Each tool call takes 2 to 3 seconds through Apps Script, covered by a short holding phrase. There is no live transfer to a person; it takes a message. The clinic, staff and prices are fictional, and it gives no medical advice. A real 88-second booking call is in the repo as docs/demo.mp4."],
  shots=[("recept-call.webp", 1600, 900, "Frame from the real booking call video: the assistant tells the caller they are booked, while a side panel shows the check_availability and book_appointment tool calls with their data.", "The real booking call: each tool call and its result appear as they happen.", "full"),
         ("recept-arch.webp", 1200, 640, "Architecture diagram: phone and browser callers reach the Vapi assistant, whose six tools call a Google Apps Script web app that writes to Calendar and Sheets.", "One call, end to end: six tools, one lock, free Google hosting.", "full")],
  hire="Missing calls at your front desk?"),

 dict(slug="ai-sales-inbox-agent", repo="ai-sales-inbox-agent", gig="AI agents and automation",
  title="An AI agent that sorts sales replies and keeps HubSpot current",
  sub="Every reply to your outbound email is classified, logged in the CRM and answered as a draft within minutes. Nothing is sent automatically: a person reads each draft and presses send.",
  stack=["n8n (self-hosted)", "Google Gemini", "HubSpot free CRM", "Gmail + Google Calendar", "lead-verify", "node:test unit tests"],
  problem=["Replies to outbound campaigns pile up. Interested prospects wait hours for an answer, out-of-office and \"not now\" replies are never followed up, unsubscribe requests get missed, and the CRM is always behind."],
  approach=["<strong>Classify.</strong> Gmail is polled every minute; own mail, bulk mail and already-processed messages are skipped. Gemini returns strict JSON (category, confidence, summary, referral, return date, proposed times). It is validated, retried once with the validator's complaints if wrong, then falls back to simple rules.",
            "<strong>Route.</strong> Interested: three free slots from Google Calendar in a reply draft, and the HubSpot deal moved to \"Meeting requested\". Questions and objections: a draft answer grounded in a knowledge base. Not now and out-of-office: a follow-up date. Referral: the new contact is created. Unsubscribe: do-not-contact. Bounce: email marked invalid. Unsure (confidence below 0.7): labelled for a person.",
            "<strong>Draft safety.</strong> The inbox workflow has no send step. A draft that states a price, percentage or count not found in the knowledge base is replaced by a plain template, and anything the knowledge base does not cover gets \"I'll confirm\".",
            "<strong>Also included.</strong> Lead prep that verifies a lead list and writes a website-based opener per company, rejecting any opener whose quote is not on the page; a daily digest of replies and hot leads; and an error workflow that alerts on failures."],
  table=dict(caption="Gemini classifier on 210 hand-written replies (live API, 9 categories)",
             head=["Subset", "Replies", "Accuracy", "Macro-F1"],
             rows=[["All replies", "210", "97.6%", "97.5%"],
                   ["Without the ambiguous ones", "185", "99.5%", "99.4%"],
                   ["Ambiguous only", "25", "84.0%", "84.4%"],
                   ["Non-English only", "34", "100.0%", "100.0%"]], hl=0),
  results=[("97.6%", "classification accuracy on 210 hand-written replies across nine categories, live on Gemini (macro-F1 97.5%)."),
           ("39 / 40", "replies fully handled end to end on real Gmail, HubSpot and Calendar, with every check passing."),
           ("$0.46", "per 1,000 replies classified at Gemini's paid prices; $0 on the free tier."),
           ("0", "emails sent to prospects automatically. Every draft waits for a person.")],
  notes=["I wrote the 210 replies by hand before any model run, including 34 non-English replies and hard cases. It is a small set and will not transfer to your inbox without a re-run on your own mail. On the 25 genuinely ambiguous replies, accuracy is 84%.",
         "The one end-to-end miss was a \"wrong person, I handle facilities\" reply labelled a referral instead of other. The same reply was right in an earlier run, so it is model variance on a borderline case.",
         "End-to-end latency was measured on a burst of 40 replies queued at once (median about 5 minutes, mostly queueing behind free-tier rate limits), not on one reply in a quiet inbox. The draft-writing calls were not metered, so a full cost per reply including drafts is not claimed.",
         "On Gemini's free tier Google may use content to improve its products; use the paid tier for confidential mail. Gmail and Gemini quotas were hit during testing and are now handled with retries and back-off."],
  shots=[("sales-arch.webp", 1200, 720, "Architecture diagram: prospect replies, a leads CSV and company websites feed self-hosted n8n workflows that use Gemini, HubSpot, Gmail and Google Calendar; a person reviews and sends.", "How it fits together. The only path to a prospect is a person pressing send.", "full"),
         ("sales-inbox-canvas.webp", 1600, 733, "n8n canvas of the inbox agent workflow from the Gmail trigger through skip rules, HubSpot lookup, Gemini classification with retry, routing, draft writing and CRM writes.", "The inbox agent workflow in n8n.", "full")],
  hire="Want every sales reply sorted and your CRM kept current?"),

 dict(slug="document-extraction-pipeline", repo="document-extraction-pipeline", gig="Document extraction",
  title="Receipts and GST invoices to checked spreadsheet rows",
  sub="A fine-tuned 4B vision model reads the page, business rules check the result, and only certain documents skip a person.",
  stack=["Qwen3.5-4B (LoRA)", "vLLM, FP8", "LangGraph", "FastAPI", "SQLite checkpoints", "n8n", "MCP server", "Python 3.12"],
  problem=["Invoices and receipts arrive as scans and PDFs. Typing them into a spreadsheet is slow, and a misread GSTIN or a wrong total is expensive when nobody notices it.",
           "The goal: extract the fields, prove they are right where possible, and put a person only in front of the documents that need one."],
  approach=["<strong>Extract.</strong> Page images go to a fine-tuned Qwen3.5-4B that answers in schema-constrained JSON. Each field gets a confidence from the token probabilities.",
            "<strong>Check.</strong> Receipts: item lines add up to the subtotal, subtotal to total. GST invoices: GSTIN checksum, quantity x rate, CGST+SGST versus IGST, tax amounts, grand total. With a purchase order and goods-received note: PO number, billed price versus PO price, billed versus received quantity.",
            "<strong>Route.</strong> A document goes straight through only if every field clears the confidence cut-off and every rule passes. Otherwise the thread pauses on a review page showing the failing rules.",
            "<strong>Export safely.</strong> Exports are keyed by a hash of the pages, document type and schema version, so a re-run or replayed approval writes once."],
  results=[("84.0", "field F1 on the CORD receipt test set. Donut re-run on the same scorer: 83.3 (84.1 in its paper)."),
           ("84% / 91%", "GST invoices fully correct on seen / never-seen layouts. Every remaining error is a misread GSTIN."),
           ("76 / 76", "planted problems stopped (wrong totals, tax errors, short deliveries, prices above PO), with 0 false alarms on correct invoices."),
           ("2.3", "pages per second with FP8 weights on an RTX 5090 laptop GPU (1.7 with bf16); about INR 6.8 per 1,000 pages."),
           ("77.3%", "of receipt line items fully right, against 66.5% for Donut."),
           ("0", "wrong invoices slipping past on the 84-91% that go straight through.")],
  notes=["Measured on held-out test sets; every threshold was chosen on separate dev data.",
         "Not state of the art on receipts: STNet reports 88.1. Receipts are the honest weak spot: no confidence cut-off reached 98% field accuracy on dev, so every receipt goes to a reviewer, pre-filled.",
         "CORD's test set is 100 receipts. The GST invoices are synthetic (no public labelled set exists), so read those numbers as an upper bound and the seen-versus-unseen comparison as the signal.",
         "Failures found along the way, such as a schema key order that broke the model's JSON and an answer limit that cut off two-page invoices, are written up in the repo's dev log."],
  shots=[("doc-extraction-review.webp", 1220, 1000, "Review page for one invoice. The seller GSTIN fails its checksum and is highlighted next to the scanned page.", "One document in the review page: a misread GSTIN caught by the checksum.", "crop"),
         ("doc-extraction-results.webp", 1600, 560, "Chart comparing field F1 and fully-correct rates against published numbers.", "Results next to published baselines.", "full")],
  hire="Need invoices, receipts or forms turned into clean rows?"),

 dict(slug="sheet-doctor", repo="sheet-doctor", gig="Excel and CSV cleanup",
  title="Sheet Doctor: messy workbook in, clean workbook and dashboard out",
  sub="Fixes only what is unambiguous, flags the rest, and logs every change by cell.",
  stack=["Python 3.10+", "uv", "FastAPI upload page", "Native Excel charts", "Self-contained HTML dashboard", "pytest (65 tests)"],
  problem=["Spreadsheets with stray spaces, numbers stored as text, mixed date formats, duplicate rows and misspelled categories cost hours of manual cleanup, and nobody trusts the totals afterwards."],
  approach=["One command turns an .xlsx or .csv into three things: a cleaned workbook (Summary, Monthly trend, Variance vs previous month, Issues, one formatted sheet per input sheet), a one-file HTML dashboard that opens offline, and an issues CSV with every change and flag by original row number.",
            "Rules fix only the unambiguous: trim whitespace, parse <code>1,00,000</code> and <code>100,000</code> grouping, currency prefixes, many date formats, and rare spelling variants of a dominant category. Day-versus-month order is inferred from evidence in the same column.",
            "The ambiguous cases are flagged, never changed: a date with no evidence for dd/mm or mm/dd, a date that does not exist, a look-alike category equally close to two values, same ID with different values, totals that do not add up. Outlier and mismatch rows are held out of the analytics until reviewed."],
  results=[("5,281 / 5,283", "planted issues detected on the seed-42 test workbook (99.96% recall, 100% precision)."),
           ("4,558 / 4,558", "cell auto-fixes correct. Row removals: 151 of 151 correct."),
           ("99.93%", "recall on five other seeds (25,000 rows), precision 100.00%, 22,724 of 22,724 cell fixes correct."),
           ("4.4 s", "engine time per 5,000-row file.")],
  notes=["The test data comes from my own generator, with the planted issues recorded in a ground-truth file. The engine was tuned against it: the first run on seed 42 scored 99.1% recall with 3 wrong auto-fixes, and rules were added after that. Seed 42 is in-sample; the other seeds are fresh draws from the same generator.",
         "Real client files contain patterns the generator does not, so expect lower recall and some false positives. The value of the table is that each rule behaves as documented and unclear cases are flagged rather than fixed.",
         "Weakest rules: outlier recall 96.8% on the held-out seeds, category variants 99.7%."],
  shots=[("dashboard.webp", 1280, 2500, "Generated HTML dashboard with revenue tiles, monthly revenue chart, category and region breakdowns and a data-quality panel.", "The generated dashboard (top of the page).", "crop"),
         ("excel-issues.webp", 1600, 728, "Issues sheet of the cleaned Excel workbook, listing sheet, row, column, original value, new value, rule and action.", "The Issues sheet, rendered by real Excel.", "crop"),
         ("excel-cleaned-orders.webp", 1600, 819, "Cleaned orders sheet in Excel with a styled header, filters and flagged cells shaded.", "A cleaned sheet: styled header, filters, frozen pane, flagged cells shaded.", "crop"),
         ("app-result.webp", 1280, 1500, "Result page of the upload app after cleaning a file.", "Upload page result.", "crop")],
  hire="Have a spreadsheet nobody trusts?"),

 dict(slug="scrape-kit", repo="scrape-kit", gig="Web scraping and data pipelines",
  title="scrape-kit: scrapers that validate, resume and report changes",
  sub="Config-driven spiders that crawl politely, validate every record and tell you what changed since the last run.",
  stack=["httpx + selectolax", "Playwright Chromium", "SQLite", "pydantic", "YAML configs", "Formatted Excel export", "pytest (23 tests)"],
  problem=["One-off scraping scripts break silently, hand over messy data and cannot tell you what changed since last week."],
  approach=["One YAML file per site (start URL, item selector, fields, pagination, optional detail pages). Static pages use httpx and selectolax; JavaScript and infinite-scroll pages use Playwright.",
            "Reliability: robots.txt is checked per host (a missing file means allowed, an unreadable one means blocked), requests have a minimum delay with jitter, retries back off exponentially and honour <code>Retry-After</code>, and one failed page never kills a run.",
            "The crawl queue and every parsed page are committed to SQLite, so <code>scrape run books --resume</code> continues after a crash without refetching finished pages.",
            "Records are deduplicated on a configured key, then validated. Each run produces a quality report, and <code>scrape diff</code> lists new items, removed items and price changes. Exports: CSV, formatted Excel, JSON, and a self-contained HTML run report."],
  results=[("1,000", "books scraped from 1,050 pages in 491 s, 100% passing validation (one run, 2026-12-07)."),
           ("100", "quotes from each of three spiders (static, JavaScript-rendered, infinite scroll): the same 100, a cross-check between engines."),
           ("16.7%", "pass rate on a hand-made dirty page (7 records, 1 duplicate, 5 invalid), showing the validator does catch problems."),
           ("23", "offline tests: extraction, validation, resume, retry and backoff, robots, rate limiting, diff logic, exports.")],
  notes=["Only sites built for scraping practice were crawled, at a 0.25 s minimum delay. They serve clean data, so 100% validation shows the pipeline works, not that the validator is lenient.",
         "Run time is dominated by the polite delay: about 2 pages per second. 0 retries and 0 failed pages occurred in these runs; retry behaviour is proven in tests with a mocked transport.",
         "The second run in the report screenshot is simulated by perturbing stored data, and it is labelled as simulated in the database and the report. A real second run produces a real diff.",
         "The README is explicit about legal limits: honour robots.txt and terms of service, no personal data without a lawful basis, no bypassing logins or bot protection. Adapting the kit to a new site is typically an hour or two of selector work."],
  shots=[("report-books-simulated.webp", 1200, 1800, "HTML run report for the books spider with summary, quality table and a simulated price-change list.", "Run report for the books spider (second run simulated).", "crop"),
         ("report-quality-issues.webp", 1200, 1500, "Run report for a dirty test page showing invalid records, a duplicate and a 16.7 percent pass rate.", "The quality report on a deliberately dirty page.", "crop")],
  hire="Need data from the web, on a schedule, that you can trust?"),

 dict(slug="lead-verify", repo="lead-verify", gig="Excel and CSV cleanup", unpushed=True,
  title="lead-verify: clean and verify a lead list before you send",
  sub="Drop in a CSV or XLSX with any column layout. Get back a cleaned workbook and a one-page report: which rows are safe to send, which are risky, which to drop, and why.",
  stack=["Python 3.12", "uv", "dnspython (MX lookups)", "rapidfuzz", "openpyxl, native Excel charts", "FastAPI upload page", "pytest"],
  problem=["Lead lists arrive as a merge of exports with different headers, mixed phone formats and near-duplicates. Bounced emails hurt sender reputation, duplicates annoy prospects, and \"john smith / JOHN SMITH / Smith, John\" makes personalisation embarrassing."],
  approach=["<strong>Detect and normalise.</strong> Columns are matched from the header and from the values, with the mapping printed and overridable in YAML. Names are split and re-cased, phones converted to E.164, websites reduced to a domain.",
            "<strong>Check the email.</strong> Syntax, typo domains (<code>gmial.com</code> corrected and logged), disposable domains, role accounts such as <code>info@</code>, and an MX lookup with A-record fallback. Close lookalikes of big providers are only suggested, never applied.",
            "<strong>Dedupe and explain.</strong> Same mailbox, same phone, or fuzzy name match at the same company. The most complete record survives and every merge is listed. Different people sharing a phone or a mailbox are not merged; they go to a Review sheet. Each row ends as valid, risky or invalid with plain-English reasons, and every edited cell is in a Changes sheet.",
            "<strong>No mailbox probing, on purpose.</strong> It does not connect to mail servers to ask whether a mailbox exists: that gets your IP blocklisted and is unreliable on catch-all domains. It runs on your machine, and the only network traffic is DNS for the domain part of addresses (or none with <code>--offline</code>)."],
  results=[("99.6%", "F1 for duplicate-pair detection, mean of three seeds of 5,000 synthetic leads (precision 99.5%, recall 99.7%)."),
           ("100%", "F1 on bad syntax, disposable, role-account and no-MX checks, on the same lists. Disposable recall is 100% by construction."),
           ("99.7%", "F1 on bad phone numbers; typo-domain detection F1 is 99.3%."),
           ("70.0%", "of planted typo domains auto-corrected (67.6 to 71.3 across seeds). The rest are flagged with a suggestion."),
           ("~6 s", "per run of 5,000 rows.")],
  notes=["The test lists are synthetic, with planted problems of known type and a fake DNS resolver. The generator and the rules were written by the same person, so the table shows the pipeline does what it claims on realistic mess; it is not an accuracy estimate for your data.",
         "Typo handling is deliberately conservative, so roughly 30% of typos need a human look. Duplicate precision is not 100%: a few hard negatives (a same-surname colleague, a shared role mailbox) were merged by mistake, and every merge is logged so it can be undone.",
         "Real DNS was only smoke-tested on small lists. The Excel Summary sheet and its charts were checked structurally, not rendered, because no Excel or LibreOffice was available.",
         "MacLeod-style surnames are not re-cased, and there is no .xls support (save as .xlsx)."],
  shots=[("lead-verify-report.webp", 1280, 2050, "One-page HTML cleaning report: rows in and out, valid, risky and invalid counts, a status bar, top issues, column mapping, changes by rule and email domains.", "The cleaning report for a synthetic 5,000-row list (simulated DNS).", "crop")],
  hire="Have a lead list you are afraid to send?"),

 dict(slug="docs-rag-assistant", repo="docs-rag-assistant", gig="AI chatbots and RAG",
  title="Chat with your documents, with every answer cited and checked",
  sub="Page-cited answers over SEC filings. Code verifies each quote, and the system says so when the answer is not in the documents.",
  stack=["Docling", "Qdrant (dense + BM25)", "Qwen3-Embedding / Reranker", "Gemma 4 26B on vLLM", "Claude Haiku, Sonnet, Opus", "AWS Lambda + API Gateway", "Terraform", "CloudWatch"],
  problem=["Questions about long filings need the right figure from the right page, sometimes from two statements at once. A chatbot that answers confidently from the wrong page is worse than none."],
  approach=["Parse with Docling (tables kept, page numbers kept), split into about 512-token chunks, index in Qdrant with dense and BM25 search, and rerank.",
            "<strong>Search for each figure, not just the question.</strong> A ratio like operating cash flow over current liabilities needs two statements, so the model first lists the figures it needs and each is searched in the right filing.",
            "<strong>Facts before answers.</strong> The model lists each figure with its source before it answers, and code checks every fact against the source it names. A figure not on the cited page is never shown as a citation.",
            "It began as a fully local system on one laptop GPU, was then evaluated against three Claude models under a protocol written down before the first paid call, and was deployed as a serverless service on AWS Sydney with alarms, a cost circuit breaker, a budget alert and staged releases, all in Terraform."],
  table=dict(caption="FinanceBench, 102 held-out test questions, all 84 filings searched at once (run 1)",
             head=["Model", "Correct", "Median s", "$ per 1,000 answers"],
             rows=[["Local Gemma 4 26B (laptop GPU)", "64.7%", "3.8", "electricity only"],
                   ["Claude Haiku 5.5", "81.4%", "6.2", "0.90"],
                   ["Claude Sonnet 5.5", "85.3%", "7.5", "15.70"],
                   ["Claude Opus 5.5", "91.2%", "9.8", "33.30"]], hl=1),
  results=[("98-99%", "correct refusals, all four models, when the company's filings are removed from the index."),
           ("64.7%", "local model, no per-answer cost, needs a 24 GB GPU. Mean of three runs: 65.0%."),
           ("81.4%", "Claude Haiku 5.5 for $0.90 per 1,000 answers; the model I deployed, chosen for cost."),
           ("19% / 50%", "published GPT-4-Turbo results on FinanceBench (shared-store and single-filing), with caveats in the README.")],
  notes=["Trade-off, stated plainly: the more accurate the model, the slower and dearer it is. Opus is 26.5 points above the local model at $33.30 per 1,000 answers; Haiku gets +16.7 points for $0.90.",
         "Grading is a number-within-1% check, then the majority of three judge models. One judge is a Claude model and it also judges Claude answers.",
         "Hidden-instruction attacks that succeeded (of 50): local 31, Haiku 3, Sonnet 23, Opus 6.",
         "The live demo is currently switched off to avoid running costs; the README holds the screenshots and the monitoring set-up."],
  shots=[("rag-results.webp", 1600, 818, "Bar chart of FinanceBench accuracy for a local model and three Claude models next to published numbers.", "Results next to published FinanceBench numbers.", "full"),
         ("rag-demo-answer.webp", 928, 1110, "Demo page answering a question about a filing, with page citations listed under the answer.", "The demo page: an answer with its page citations.", "crop")],
  hire="Want an assistant that cites its sources and admits when it doesn't know?"),

 dict(slug="site-concierge", repo="site-concierge", gig="AI chatbots and RAG", unpushed=True,
  title="site-concierge: a website assistant that answers from your pages or takes a lead",
  sub="One script line adds a chat widget that cites the page each answer came from. When the site does not have the answer, it says so and offers to take the visitor's details.",
  stack=["Python", "FastAPI", "SQLite", "BM25 + bge-small embeddings (ONNX)", "MiniLM cross-encoder", "Qwen2.5-1.5B (llama.cpp) or Claude, optional", "Shadow DOM widget", "pytest (67 tests)"],
  problem=["A small-business site gets the same questions again and again (prices, hours, insurance), and a generic chatbot will happily make up an answer. A wrong price or policy is worse than no chatbot, and a visitor with a question the site cannot answer is a lost lead."],
  approach=["<strong>Crawl your site.</strong> Same domain only, <code>robots.txt</code> obeyed, sitemap read, rate-limited. Each page is split into chunks that keep the URL and heading path. PDFs, Markdown and text files go through the same chunker.",
            "<strong>Retrieve, then decide whether to answer.</strong> BM25 plus a small CPU embedding model, then a cross-encoder and a small logistic gate over eight signals. Below the line it refuses, shows a lead form, and logs the question as unanswered.",
            "<strong>Answer with sources.</strong> The default backend quotes sentences from your own pages, so it cannot invent anything. A local model or Claude can be switched on for smoother wording; if one is unreachable it falls back to the quoting backend. No API key is needed to run it.",
            "<strong>Embed and run.</strong> One <code>&lt;script&gt;</code> line before <code>&lt;/body&gt;</code> (WordPress, Shopify and Wix instructions are in the README). The admin page shows conversations with their sources, unanswered questions grouped and counted, leads with CSV export, and a re-crawl button."],
  table=dict(caption="Frozen final test: 30 answerable and 30 unanswerable questions, extractive backend unless stated",
             head=["Refusal gate", "Correct refusal", "False refusal", "Answer has fact"],
             rows=[["Gate v1, extractive", "66.7%", "10.0%", "86.7%"],
                   ["Gate v2, extractive (shipped)", "86.7%", "20.0%", "80.0%"],
                   ["Gate v1, local Qwen2.5-1.5B", "86.7%", "10.0%", "80.0%"],
                   ["Gate v2, local Qwen2.5-1.5B", "93.3%", "20.0%", "70.0%"]], hl=1),
  results=[("86.7%", "of unanswerable questions correctly refused with gate v2 (66.7% with v1); 93.3% with the local model."),
           ("20.0%", "false refusals with v2: 6 of 30 answerable questions refused, up from 10.0% with v1."),
           ("168 ms", "median time per question on a laptop CPU, 273 ms at the 95th percentile (extractive, v2)."),
           ("73.3%", "of answers cite the right page with v2 (83.3% with v1)."),
           ("67", "tests: crawler, chunking, retrieval, refusal, leads, API and backends.")],
  notes=["The goal was at least 90% correct refusal with at most 5% false refusal. It was not reached. Gate v2 buys 20 points of correct refusal and pays for it with 10 points of false refusal: it now refuses short factual questions such as \"what number do I call\".",
         "The final test was written and hashed before the v2 gate existed and was run once per backend and gate version. With 30 questions per class, one question is 3.3 points, and I wrote the questions myself on one fictional dental-practice site.",
         "Still let through on the final test: the ferry departure time, an insurance annual maximum, a toothbrush brand and dentures, where the passage shares most words with the question but lacks the asked-for fact. The earlier question sets were tuned on or seen, so their numbers are not out-of-sample.",
         "The Claude backend is covered by unit tests against a mocked transport only; it has not been run live. Gate weights are fitted to the demo site, so refit them on your own questions."],
  shots=[("concierge-widget.webp", 1280, 860, "Demo dental-practice website with the chat widget open, showing two answers about a cleaning price and accepted insurance, each with a linked source.", "The widget on the fictional demo site: two cited answers.", "full"),
         ("concierge-unanswered.webp", 1280, 640, "Admin page listing unanswered visitor questions grouped and counted.", "Admin: unanswered questions, a to-do list of pages to write.", "crop")],
  hire="Want a website assistant that cites your pages and captures the leads it cannot answer?"),

 dict(slug="catalog-automation-agent", repo="catalog-automation-agent", gig="AI agents and automation",
  title="An agent that tags products from photos and asks a person when unsure",
  sub="Fetch, tag, auto-approve or ask a reviewer, write back. Crash-safe, and connected to the tools a shop already uses.",
  stack=["LangGraph", "vLLM + Qwen3.5-4B (fine-tuned)", "FastAPI", "MCP server", "n8n", "Shopify GraphQL", "Slack, Google Sheets", "Docker"],
  problem=["Online catalogues need attributes such as neckline or heel height for search filters, but sellers leave them blank or get them wrong. Filling them by hand does not scale, and an unattended model needs a safety net."],
  approach=["<strong>Tag.</strong> A fine-tuned vision model (from visual-product-tagging) answers from the allowed values only, with a confidence score.",
            "<strong>Route.</strong> Confidence at or above 0.72, chosen on validation for a 95% accuracy target, is written back. Anything lower pauses for a person. In QC mode, a listing whose stated value the model confidently contradicts is flagged instead.",
            "<strong>Pause and resume.</strong> A waiting product is a paused LangGraph thread. Approving it in the review page, the API, Google Sheets or from Claude resumes that thread.",
            "<strong>Write safely.</strong> Every write carries an idempotency key, so a retried or replayed write is applied once. Only temporary errors are retried."],
  results=[("79.2%", "of 1,610 test products tagged automatically at 94.6% accuracy; 20.8% go to a reviewer. After review: 95.7%."),
           ("67.8%", "of wrong listing attributes caught in QC mode at 90.0% precision, with false alarms on 1.8% of correct listings."),
           ("0 / 0", "products lost / written twice with 10% of API calls failing, 5% of replies lost and the agent killed mid-run (1,000 products)."),
           ("45 /s", "products per second with FP8 weights on an RTX 5090 laptop GPU (30 with bf16), about INR 0.35 per 1,000.")],
  notes=["Measured on ImplicitAVE (hand-checked test set, 1,610 products); every threshold chosen on a separate dev set.",
         "QC is measured on synthetic random corruptions, which are easier to spot than real seller mistakes, so treat 67.8% as an upper-end estimate.",
         "The Shopify connector is tested against recorded API responses, not a live store. The review page has no login: keep the API on localhost or put it behind auth.",
         "Two measurements changed the code: a parity check caught a silent 46-point accuracy drop from a JSON formatting flag, and profiling found per-step checkpointing was costing 10 products per second."],
  shots=[("catalog-review-queue.webp", 800, 609, "Review queue page listing products waiting for a person to pick an attribute value.", "The review queue.", "full"),
         ("catalog-throughput.webp", 1600, 640, "Chart of throughput for the tagger alone and the full agent, in bf16 and FP8.", "Throughput: tagger alone versus full agent, bf16 versus FP8.", "full")],
  hire="Have a routine task an agent could do, with a person for the odd cases?"),

 dict(slug="n8n-ai-workflows", repo="n8n-ai-workflows", gig="AI agents and automation",
  title="n8n + AI workflows: lead qualification, invoice inbox, daily digest",
  sub="Three importable n8n workflows with LLM steps, retries, idempotency and a shared error handler, tested end to end against local mocks.",
  stack=["n8n 2.50 (self-hosted)", "Anthropic- or OpenAI-shaped LLM calls", "Google Sheets, Slack, Gmail (swappable)", "Extract From File (PDF)", "RSS", "Node test runner", "Playwright screenshots"],
  problem=["Small teams lose hours to the same chores: reading web-form enquiries, re-typing emailed invoices, skimming news feeds. Simple automations break the first time the AI returns bad JSON or an API is down, and nobody notices."],
  approach=["<strong>Lead intake.</strong> A webhook receives the form, rejects junk (bad syntax, disposable domains, spam, honeypot), drops duplicates by looking the email up in the sheet, asks the LLM for a score, tier, summary and reply draft, pings Slack for hot leads, appends the row and creates a Gmail draft.",
            "<strong>Invoice inbox.</strong> PDF text is extracted, fingerprinted so a re-sent invoice is a no-op, fields are pulled by the LLM, then checked: subtotal plus tax equals total, sane tax rate, valid and recent date, known currency. Clean invoices go to the sheet; the rest go to a needs-review tab with reasons.",
            "<strong>Daily digest.</strong> RSS feeds are merged and de-duplicated, already-sent stories skipped, the LLM writes a short digest for Slack and email, and stories are only marked as sent after delivery succeeds.",
            "<strong>Failure handling.</strong> LLM output is schema-checked; bad JSON or an outage falls back to a rule-based result and is flagged, never dropped. Writes retry three times, and a shared error workflow alerts Slack and logs the failure. Every external URL lives in one Config node, so swapping a mock for the real service touches one node."],
  results=[("53 / 53", "end-to-end checks passed by firing fixtures through the live workflows (29 leads, 17 invoices, 7 digest)."),
           ("12 / 5 / 3", "valid leads stored, junk rejected with the right reason, duplicates ignored, out of 20."),
           ("7 + 3", "correct invoices to the sheet, wrong-total invoices to review; a re-sent PDF adds nothing."),
           ("~330 ms", "median webhook round trip on a laptop, including a 250 ms simulated LLM delay.")],
  notes=["The LLM, sheets, Slack and Gmail are local mocks, so the tests prove the plumbing, validation, fallbacks and routing, not real model quality. The swap to Claude or OpenAI, Google Sheets, Slack and Gmail is documented node by node but was not run against the live APIs.",
         "Test invoices are simple generated one-page PDFs; scanned PDFs would need OCR and land in review. Only n8n 2.50.8 was tested."],
  shots=[("n8n-lead-intake-canvas.webp", 1600, 720, "n8n canvas of the lead intake workflow: webhook, config, validation, duplicate lookup, LLM qualification with fallback, Slack alert, sheet append and reply draft.", "Lead intake workflow in n8n.", "full"),
         ("n8n-lead-intake-execution.webp", 1600, 720, "A successful execution of the lead intake workflow with every node green; the execution list shows the deliberate failures from the fault-injection tests.", "A successful run. Red runs in the list are the fault-injection tests.", "full"),
         ("n8n-invoice-inbox-canvas.webp", 1600, 720, "n8n canvas of the invoice inbox workflow: PDF extraction, fingerprint lookup, LLM extraction, validation rules and routing to the sheet or review queue.", "Invoice inbox workflow.", "full")],
  hire="Have a chore your team repeats every day?"),

 dict(slug="visual-product-tagging", repo="visual-product-tagging", gig="Computer vision",
  title="A 4B vision model that tags product attributes close to GPT-4V",
  sub="Fine-tuned in 48 minutes on one laptop GPU, with a confidence score so uncertain answers go to a person.",
  stack=["Qwen3.5-4B (LoRA)", "vLLM", "ImplicitAVE benchmark", "Python"],
  problem=["Search filters need attributes like sleeve style or boot type. The value is rarely in the title and has to be inferred from the photo, which needs a vision model. Paid APIs add cost and send your images elsewhere."],
  approach=["LoRA fine-tune of a 4-billion-parameter vision-language model on the benchmark's training data, served with vLLM.",
            "Each answer carries the model's probability for the value it chose. The cut-off for each accuracy target was chosen on separate validation questions, then applied unchanged to the test set."],
  table=dict(caption="ImplicitAVE test set, 1,610 hand-checked questions, accuracy %",
             head=["Setup", "Clothing", "All", "INR / 1,000"],
             rows=[["Qwen3.5-4B, fine-tuned (this project)", "88.0", "85.3", "0.67"],
                   ["GPT-4V (paper)", "77.4", "86.8", "paid API"],
                   ["Gemma 4 26B-A4B, zero-shot", "82.7", "82.2", "2.75"],
                   ["Best fine-tuned model in the paper (LAVIN)", "65.9", "67.8", "-"]], hl=0),
  results=[("85.3%", "overall, 1.4 points below GPT-4V and 17.5 points above the best fine-tuned model in the benchmark paper."),
           ("79%", "of products auto-accepted at 94.6% accuracy (target 95%); the other 21% flagged for review."),
           ("48 min", "LoRA fine-tune, 9.7 GB peak GPU memory; serves 24 questions per second with vLLM."),
           ("INR 0.67", "per 1,000 products, against INR 2.75 for a 26B model that scores 82.2.")],
  notes=["What did not work: sending hard cases to the bigger model. With the cut-off chosen on validation, the cascade scored 85.3%, no better than the fine-tuned small model alone, and cost more (INR 0.99 versus 0.67 per 1,000).",
         "Ahead of GPT-4V in 2 of 5 domains (Clothing and Jewelry and accessories); behind in the others. Comparison rows are the results reported in the benchmark paper."],
  shots=[("tagging-review.webp", 960, 570, "Line chart of accuracy of auto-accepted products against the share auto-accepted, with a dashed 95 percent target line.", "Accuracy of auto-accepted answers as the cut-off moves; the rest go to a person.", "full")],
  hire="Have a product catalogue or image set that needs labels?"),

 dict(slug="efficient-smolvla-voice-to-action", repo="efficient-smolvla-voice-to-action", gig="Robotics prototype",
  title="Faster robot policy, plus a voice-to-action pipeline",
  sub="Two LeRobot settings and one small patch make each SmolVLA decision 7.7x faster at the same task success. Then a spoken command drives the simulated robot.",
  stack=["SmolVLA / LeRobot", "LIBERO simulator", "torch.compile", "Whisper large-v3-turbo", "Qwen3.5-4B router", "Python"],
  problem=["A vision-language-action policy takes about 111 ms per decision on a laptop GPU, which is slow for closed-loop control. And a robot you can only drive from code is hard to demo or use."],
  approach=["<strong>Speed.</strong> Nothing retrained. Three changes: <code>compile_model=True</code> (an existing LeRobot setting), <code>num_steps=1</code> (one denoising step instead of 10, also existing), and batching both camera images through the vision encoder in one call (my small patch, adapted from a pattern in a merged LeRobot PR).",
            "<strong>Voice.</strong> A recorded line is trimmed and transcribed by Whisper, mapped by word rules and then a language model to one of 10 LIBERO-Goal commands, a stop, a continue, or a refusal, and carried out by the tuned policy. A sentence with \"then\" becomes two commands.",
            "The pass rules for the voice demo were written before the runs, with every amendment dated in the repo."],
  table=dict(caption="400 closed-loop LIBERO episodes (4 suites x 10 tasks x 10 episodes), batch 1",
             head=["Measure", "Original", "Tuned", "Change"],
             rows=[["Median time per decision", "111.0 ms", "14.4 ms", "7.70x faster"],
                   ["GPU energy per decision", "11.00 J", "1.44 J", "7.64x less"],
                   ["LIBERO task success", "82.00% (328/400)", "82.00% (328/400)", "+0.00 pts"],
                   ["First-call startup", "0.48 s", "152-161 s cold, 6.5 s warm", "slower to start"]], hl=-1),
  results=[("7.70x", "faster median decision; 99th percentile 8.75x faster."),
           ("7.64x", "less GPU energy per decision (idle power included); a repeat session gave 7.60x and 7.42x."),
           ("82.0%", "task success before and after, 95% interval -3.3 to +3.3 points."),
           ("11 / 12", "voice runs where the robot did the task (4 command lines x 3 layouts); 5 of 5 lines routed correctly.")],
  notes=["The trade-off is startup: the first start compiles for about 2.5 minutes; later starts that reuse the compile cache take 6.5 seconds.",
         "The 1-step setting was only shown to keep accuracy on LIBERO. The code as measured also contained a LeRobot PR by another author; a check without it ran at 15.4 ms against 13.8-14.5 ms for the measured code.",
         "Voice demos are my own recorded voice in the simulator, not a real robot. A misheard word (bowl heard as ball) is refused rather than acted on."],
  shots=[("smolvla-meters.webp", 1600, 900, "Side-by-side frames of the original and tuned policy with think-time and energy counters.", "Same episode, original and tuned, with measured time and energy per decision.", "full"),
         ("smolvla-voice.webp", 1280, 720, "Frame from the voice-to-action demo in the LIBERO simulator.", "Voice to action in the simulator.", "full")],
  hire="Prototyping a vision or robotics idea and want it measured honestly?"),

 dict(slug="llm-eval-studio", repo="llm-eval-studio", gig="LLM evaluation",
  title="llm-eval-studio: measure prompts and models before you ship them",
  sub="Run a prompt x model grid over a dataset, score every answer, open the trace of any item, and diff two runs to see exactly which items regressed.",
  stack=["Python 3.12, FastAPI", "SQLAlchemy 2 + SQLite", "llama.cpp llama-server (GGUF)", "OpenAI, Anthropic, any OpenAI-compatible API", "Next.js + TypeScript + Tailwind", "NVML energy sampling", "pytest, Vitest, Playwright", "GitHub Actions"],
  problem=["A prompt change or a model swap is usually judged by eyeballing a few answers. A change that fixes three examples can quietly break thirty others, and nobody knows what each answer costs in time, money or GPU energy."],
  approach=["<strong>Run.</strong> Pick a dataset, a prompt version and a model. Items run concurrently, with retries and live progress. Local GGUF models are started and stopped through llama-server, one at a time to fit a 6 GB GPU. API models switch on when their key is set, and mock models let the whole app run without a GPU.",
            "<strong>Score.</strong> Deterministic scorers (exact and numeric match, contains, regex, JSON validity, per-field JSON match, label match) plus an optional LLM judge. When both run, the run reports how often the judge agrees with the deterministic check, with Cohen's kappa.",
            "<strong>Inspect.</strong> Every result keeps the messages sent, the raw request and response, latency, time to first token and the judge's reasoning, one click from the results table.",
            "<strong>Compare.</strong> Two runs on the same dataset side by side: pass-rate and latency deltas, and items grouped as improved, regressed, still passing or still failing, regressions first. Local runs also report GPU energy in Wh, sampled through NVML."],
  table=dict(caption="Prompt v1 versus v2, pass rate on the full dataset (local GGUF models, temperature 0, RTX 3060 Laptop)",
             head=["Dataset and prompt change", "Qwen2.5 1.5B", "Gemma 3 1B", "Qwen3 1.7B"],
             rows=[["GSM8K (100): direct answer to step by step", "13.0% to 47.0%", "5.0% to 49.0%", "77.0% to 74.0%"],
                   ["Banking77 (80): zero-shot to few-shot", "82.5% to 92.5%", "50.0% to 68.8%", "83.8% to 92.5%"],
                   ["GST invoices (50): plain to schema + rules", "2.0% to 88.0%", "2.0% to 4.0%", "0.0% to 50.0%"]], hl=-1),
  results=[("2% to 88%", "of GST invoices with every field right for Qwen2.5 1.5B, from adding a schema and rules to the prompt."),
           ("82.5% to 92.5%", "on Banking77 intents for the same model, from zero-shot to few-shot."),
           ("98-99%", "agreement between the LLM judge (Qwen3 4B) and exact numeric checking on GSM8K, Cohen's kappa 0.95-0.97."),
           ("3", "test layers in CI: pytest for the backend, Vitest for the UI, Playwright end to end against mock models.")],
  notes=["Prompt v2 is not always better: step-by-step lowered Qwen3 1.7B on GSM8K from 77% to 74%, and Gemma 3 1B barely moved on invoices (2% to 4%). That is why it measures per model.",
         "Llama 3.2 3B failed to run in this benchmark batch, as did one judge re-run. They are marked failed in the results table, not left out.",
         "Latency includes queueing (4 concurrent requests on one llama-server). Energy is whole-GPU board power, so it includes anything else using the GPU at the time.",
         "The GST invoices are synthetic, from a seeded script; GSM8K (MIT) and Banking77 (CC-BY-4.0) are public test sets. API models were not part of this benchmark run. Screenshots of the web UI are not published yet; the chart below is drawn from the benchmark results file."],
  shots=[("llm-eval-prompts.webp", 1600, 600, "Three grouped bar charts of pass rate for prompt version 1 and version 2 on GSM8K, Banking77 and GST invoices, for three small local models.", "Prompt v1 versus v2 for three small local models, from the repo's benchmark results.", "full")],
  hire="Changing a prompt or a model and want to know what it breaks?"),

 dict(slug="pick-place-imitation", repo="pick-place-imitation", gig="Robotics prototype",
  title="Teaching a robot arm to pick and place from 300 demonstrations",
  sub="A Franka Panda in MuJoCo, a scripted expert and two learned policies, tested on the same 100 seeded episodes with robustness checks and latency on a laptop GPU.",
  stack=["MuJoCo + Menagerie", "PyTorch", "Diffusion policy (DDIM)", "Behaviour cloning (MLP)", "Differential IK (my own)", "HDF5 dataset", "uv, pytest"],
  problem=["Teaching a robot by demonstration is quick to demo and hard to trust. A policy that succeeds on the training layout can fall apart when objects move or sensors are noisy, and without the same seeded test for every policy there is no honest way to choose between them."],
  approach=["<strong>Scene and controller.</strong> A Panda arm, a bin and three coloured cubes at random poses, built in code. The arm is driven by a damped-least-squares inverse-kinematics controller I wrote, taking end-effector moves plus a gripper command at 20 Hz: the action space most pick-and-place robot datasets use.",
            "<strong>Demonstrations.</strong> A scripted expert that knows the true object positions collected 300 demonstrations, 300 of them successful, each with an instruction such as \"put the red cube in the bin\" and camera images for later vision-language-action work. Noise was added to the executed actions while the clean action was recorded, so the data also shows how to recover from mistakes.",
            "<strong>Policies.</strong> An MLP behaviour-cloning policy and a diffusion policy, both predicting short chunks of future actions.",
            "<strong>Evaluation.</strong> 100 seeded episodes per cell, the same seeds for every policy: nominal, 1 cm and 3 cm position noise, unseen cube positions, and added clutter."],
  table=dict(caption="Success rate over 100 held-out seeded episodes per cell",
             head=["Policy", "Nominal", "Noise 1 cm", "Noise 3 cm", "Unseen positions", "Clutter"],
             rows=[["Scripted expert (true positions)", "100%", "n/a", "n/a", "96%", "100%"],
                   ["MLP behaviour cloning", "94%", "96%", "28%", "68%", "94%"],
                   ["Diffusion policy", "100%", "100%", "64%", "95%", "100%"]], hl=2),
  results=[("100%", "success for the diffusion policy on 100 held-out episodes; 95% on unseen cube positions, where even the expert reaches 96%."),
           ("68% vs 95%", "behaviour cloning versus diffusion on unseen positions: the real generalisation gap."),
           ("18.6 ms", "diffusion inference per executed action (149 ms per 8-action chunk) on an RTX 3060 Laptop; behaviour cloning needs 0.30 ms."),
           ("73 vs 2.3 min", "training time, diffusion versus behaviour cloning, for +6 points nominal and much better robustness.")],
  notes=["Plain behaviour cloning on the raw state reached only 33% (10% with noise augmentation): it held the cube without lifting it toward the bin. Seven end-effector-relative input features fixed it, giving 94%.",
         "With 100 episodes, a gap of a few points (94% versus 96%) is not significant; 94% versus 100%, 28% versus 64% and 68% versus 95% are.",
         "Both policies collapse at 3 cm of position noise (the cube is 4 cm wide). They read true object positions from the simulator, not from a camera.",
         "The image-based policy (ResNet-18) is coded and tested but was not trained, because the time budget ran out, so no number is reported for it. One training seed per policy; simulation only."],
  shots=[("ppi-hero.webp", 960, 720, "Simulated Franka Panda arm gripping a blue cube next to an orange bin, with red and green cubes on the table and the instruction to drop the blue cube in the bin.", "The diffusion policy on a held-out episode, carrying the blue cube to the bin.", "full"),
         ("ppi-robustness.webp", 1425, 600, "Bar chart of success rate for the scripted expert, behaviour cloning and diffusion policy under nominal, noise, unseen-position and clutter conditions.", "Success over 100 held-out episodes per condition, with 95% intervals.", "full")],
  hire="Prototyping a robot-learning idea and want it measured honestly?"),

 dict(slug="quadruped-rl", repo="quadruped-rl", gig="Robotics prototype",
  title="A four-legged robot learns to walk on command, with PPO written from scratch",
  sub="A Unitree Go1 in MuJoCo follows a joystick-style speed and turn command. The PPO trainer is my own, and the results include where the policy still falls over.",
  stack=["MuJoCo + Menagerie Go1", "PyTorch", "PPO (my own implementation)", "Asymmetric actor-critic", "Domain randomisation", "Multiprocess CPU rollouts", "uv, pytest"],
  problem=["Legged robots are usually trained with large frameworks that hide the details. The aim here was a small, readable trainer that gets a quadruped walking on a laptop CPU, and an honest test of what the resulting policy can and cannot handle."],
  approach=["<strong>Task.</strong> The robot gets a command (forward, sideways and turning speed) and must follow it. It is controlled at 50 Hz through joint-position offsets around the standing pose, tracked by a torque-limited PD controller.",
            "<strong>Training.</strong> PPO with an asymmetric actor-critic: the policy sees only noisy on-board readings, while the critic also sees privileged simulator state. Friction, mass, controller gains and random pushes are randomised during training.",
            "<strong>Engineering.</strong> Rollouts run in parallel worker processes on the CPU, about 2,500 environment steps per second during training, which beat the GPU for this small network. All task, observation and reward definitions live in one module, ready to port to a GPU simulator.",
            "<strong>Evaluation.</strong> 50 seeded 10-second episodes per scenario, plus robustness tests on floor friction and pushes."],
  table=dict(caption="50 seeded 10-second episodes per scenario; tracking error is RMSE",
             head=["Command", "Speed error (m/s)", "Turn error (rad/s)", "Falls"],
             rows=[["Stand still", "0.005", "0.009", "0%"],
                   ["Forward 0.5 m/s", "0.037", "0.033", "0%"],
                   ["Forward 1.0 m/s", "0.075", "0.064", "0%"],
                   ["Backward 0.4 m/s", "0.058", "0.049", "0%"],
                   ["Sideways 0.3 m/s", "0.117", "0.044", "0%"],
                   ["Turn 1.0 rad/s", "0.014", "0.047", "0%"],
                   ["Arc: 0.5 m/s while turning 0.5 rad/s", "0.055", "0.031", "0%"]], hl=-1),
  results=[("0%", "falls in all seven command scenarios, 50 episodes each."),
           ("0.075 m/s", "speed-tracking error at a 1.0 m/s forward command."),
           ("2%", "falls under the full training randomisation with sensor noise and pushes; 0% on floors more slippery than any seen in training."),
           ("7,671", "environment steps per second with 64 environments on 8 CPU workers.")],
  notes=["Training was cut off at about 3.8 million steps (about 25 minutes) by a process restart, not by convergence; the plan was 150 minutes. Every number here is for a partially trained policy.",
         "It fails on floors grippier than the training range: at friction 1.6 and 2.0 it falls in every episode, within about 1.7 seconds.",
         "Large pushes knock it over: 60% falls with 1.0 m/s pushes every 2 seconds and 98% with 1.5 m/s. With 0.5 m/s pushes, 0%.",
         "Simulation only. The GPU training path crashed with a CUDA error on the development laptop, so training ran on the CPU."],
  shots=[("qrl-walk.webp", 800, 544, "Simulated Unitree Go1 quadruped walking on a checkered floor, with the commanded and measured velocity shown above it.", "Walking at a 0.8 m/s command; the overlay shows the measured speed.", "full"),
         ("qrl-eval.webp", 1600, 492, "Two bar charts: velocity-tracking error per command scenario, and fall rate under friction changes and pushes.", "Tracking error per scenario (left) and falls under friction changes and pushes (right).", "full")],
  hire="Need a robot controller trained and tested in simulation?"),

 dict(slug="swarm-coordination-lab", repo="swarm-coordination-lab", gig="Multi-robot systems",
  title="Coordinating a robot swarm: formations, coverage and search",
  sub="A from-scratch multi-robot simulator with seeded benchmarks, packet loss and robot failures, plus the same controller running on physics-simulated robots in MuJoCo.",
  stack=["Python 3.12 + NumPy", "Control barrier functions", "Consensus control", "Voronoi coverage (Lloyd)", "Frontier exploration", "MuJoCo", "pytest (33 tests)"],
  problem=["Teams of robots (drones, farm vehicles, warehouse fleets) have to hold a shape without colliding, spread over an area and find things together, while messages get lost and robots fail. Each behaviour has textbook methods; what matters in practice is how they compare under the same failures."],
  approach=["<strong>Formations.</strong> Each robot uses only its neighbours' positions to agree on the shape (consensus control). A control barrier function changes its velocity as little as possible to keep a 0.5 m safety distance, using on-board range sensing so lost messages cannot weaken it.",
            "<strong>Coverage.</strong> Robots spread over an area weighted by two hotspots using Lloyd's algorithm on Voronoi cells, then re-partition when two of them fail.",
            "<strong>Search.</strong> Six robots look for five hidden targets in a 40 x 40 m world with obstacles. Three strategies run on the same worlds: random walk, a lawnmower sweep with one strip per robot, and frontier exploration with maps shared over a range-limited radio.",
            "<strong>Benchmarks.</strong> Every scenario runs over fixed seeds with packet loss and failure injection, and the same seed gives bit-identical runs. The formation controller also drives eight two-wheeled robots in MuJoCo physics."],
  table=dict(caption="Search: time to find all 5 targets with 6 robots over 30 seeded worlds (mean and std; a run that times out counts as 400 s)",
             head=["Strategy", "All robots working", "3 of 6 fail at 60 s"],
             rows=[["Random walk", "146.6 ± 71.1 s (29/30 done)", "213.7 ± 118.2 s (25/30)"],
                   ["Lawnmower sweep", "55.9 ± 15.5 s (30/30)", "165.0 ± 166.4 s (20/30)"],
                   ["Frontier, shared map", "91.8 ± 10.3 s (30/30)", "113.6 ± 19.4 s (30/30)"]], hl=-1),
  results=[("0.580 m", "closest approach between any two robots over 120 formation runs with up to 30% packet loss (safety radius 0.5 m)."),
           ("63%", "lower coverage cost with Lloyd's algorithm than random placement, and 22% lower than a static grid."),
           ("30 / 30", "searches finished by frontier exploration with 3 of 6 robots failed, against 20 / 30 for the lawnmower sweep."),
           ("33", "tests, including bit-identical reruns from the same seed.")],
  notes=["When nothing fails, the simple lawnmower sweep beats frontier exploration (55.9 s against 91.8 s). Frontier only wins when robots die, because a dead robot's strip is never searched. The frontier policy was not tuned.",
         "With 20 robots the V formation converged within 40 s in only 5 of 10 runs. Packet loss barely slowed formations, which reflects the hold-last-value design, not proof against bursty loss or delay.",
         "The collision-avoidance guarantee holds in theory for idealised robots; here it is checked across seeds with a 0.08 m margin. Some parts are centralised (slot assignment, Voronoi partition), and the search sensor has no noise or occlusion.",
         "The MuJoCo robots are simple boxes on two wheels, and their formation had not fully converged by the end of the 30 s demo. Run on Windows 11 only; Linux is untested."],
  shots=[("swarm-coverage.webp", 1344, 672, "Twelve robots spread over Voronoi cells around two hotspots, next to a chart of coverage cost falling below the static grid baseline.", "Lloyd coverage: Voronoi cells around two hotspots, and the cost falling below the grid baseline.", "full"),
         ("swarm-formation.webp", 1008, 756, "Twelve robots holding a V formation, joined by their communication links.", "Twelve robots in a V formation, using only neighbour information.", "full"),
         ("swarm-search.webp", 1600, 427, "Three charts: search time by strategy, search time as radio range shrinks, and search time as robots fail.", "Search over 30 seeds: by strategy, by radio range and under robot failures.", "full")],
  hire="Need multi-robot or control algorithms prototyped and benchmarked?"),
]

def page(c, i):
    prev_c, next_c = CASES[i-1], CASES[(i+1) % len(CASES)]
    stack = "".join(f"<li>{e(s)}</li>" for s in c["stack"])
    paras = lambda xs: "".join(f"<p>{x}</p>" for x in xs)
    res = "".join(f"<div><dt>{e(n)}</dt><dd>{e(t)}</dd></div>" for n, t in c["results"])
    tbl = ""
    if c.get("table"):
        t = c["table"]
        rows = ""
        for ri, r in enumerate(t["rows"]):
            cls = ' class="hl"' if ri == t["hl"] else ""
            rows += f"<tr{cls}>" + "".join(f'<td class="n">{e(x)}</td>' if ci else f"<td>{e(x)}</td>" for ci, x in enumerate(r)) + "</tr>"
        tbl = f'<div class="tscroll"><table class="cmp"><caption>{e(t["caption"])}</caption><thead><tr>' + "".join(f"<th scope='col'>{e(h)}</th>" for h in t["head"]) + f"</tr></thead><tbody>{rows}</tbody></table></div>"
    notes = "<ul>" + "".join(f"<li>{e(n)}</li>" for n in c["notes"]) + "</ul>"
    shots = ""
    for f, w, h, alt, cap, mode in c["shots"]:
        shots += f'<figure class="shot {"full" if mode=="full" else "crop"}"><div class="frame"><img src="../assets/img/{f}" width="{w}" height="{h}" loading="lazy" alt="{e(alt)}"></div><figcaption>{e(cap)}</figcaption></figure>'
    one = " one" if len(c["shots"]) == 1 else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{e(c['title'])} · Sisir Kausthubh</title>
<meta name="description" content="{e(c['sub'])}">
<meta name="theme-color" content="#0B1634">
<link rel="preload" href="../assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../assets/css/site.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230B1634'/%3E%3Cpath d='M9 22h14M9 16h14M9 10h14' stroke='%23EBAE7F' stroke-width='2'/%3E%3C/svg%3E">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="band short">
  <div class="wrap">
    <header class="head">
      <a class="brand" href="../index.html">Sisir Kausthubh <span>AI/ML + automation</span></a>
      <nav class="nav" aria-label="Main">
        <a href="../index.html#work" class="hide-sm">Work</a>
        <a href="../index.html#services" class="hide-sm">Services</a>
        <a href="../index.html#contact">Contact</a>
        <a class="btn primary" data-link="upwork" href="https://www.upwork.com/freelancers/~01c7de034bef5d603e">Hire me</a>
      </nav>
    </header>
    <div class="case-hero">
      <p class="crumb"><a href="../index.html#work">Selected work</a> / {e(c['gig'])}</p>
      <h1>{e(c['title'])}</h1>
      <p class="sub">{e(c['sub'])}</p>
      <ul class="stack" aria-label="Stack">{stack}</ul>
    </div>
  </div>
</div>

<main id="main" class="case-body">
  <div class="wrap">
    <div class="case-grid"><h2><span class="n">01</span>Problem</h2><div class="prose">{paras(c['problem'])}</div></div>
    <div class="case-grid"><h2><span class="n">02</span>Approach</h2><div class="prose">{paras(c['approach'])}</div></div>
    <div class="case-grid"><h2><span class="n">03</span>Measured result</h2><div>{tbl}<dl class="results">{res}</dl><div class="prose">{notes}</div></div></div>
    <div class="case-grid"><h2><span class="n">04</span>Screenshots</h2><div class="shots{one}">{shots}</div></div>
    <div class="case-grid"><h2><span class="n">05</span>Links</h2><div class="prose"><p class="linkrow">{"" if c.get("unpushed") else ""}<a class="btn solid" href="{GH}{c['repo']}" target="_blank" rel="noopener">Code and README on GitHub <span class="arr" aria-hidden="true">&rarr;</span></a></p><p style="font-size:15px;color:var(--muted)">Every number on this page comes from that README. The README also lists the commands that reproduce it.</p></div></div>
    <nav class="pn" aria-label="Other case studies">
      <a href="{prev_c['slug']}.html"><small>Previous</small><strong>{e(prev_c['title'])}</strong></a>
      <a href="{next_c['slug']}.html"><small>Next</small><strong>{e(next_c['title'])}</strong></a>
    </nav>
  </div>
</main>

<div class="cta-band"><div class="wrap">
  <p>{e(c['hire'])}</p>
  <a class="btn primary" data-link="upwork" href="https://www.upwork.com/freelancers/~01c7de034bef5d603e">Hire me on Upwork <span class="arr" aria-hidden="true">&rarr;</span></a>
</div></div>
<footer><div class="wrap"><span>&copy; 2026 Sisir Kausthubh &middot; <a href="../index.html#contact">All contact links</a></span><span>Static site, no trackers.</span></div></footer>
<script src="../assets/js/site.js"></script>
</body>
</html>
"""

for i, c in enumerate(CASES):
    (OUT / f"{c['slug']}.html").write_text(page(c, i), encoding="utf-8")
    print("wrote", c["slug"])
