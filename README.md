<div align="center">

# Kevin Arce

**AI Native Engineer at TELUS Digital**<br>
Computer Science Engineer · MSc Quantum Computing (in progress) · El Salvador, UTC−6

<img src="assets/bloch-cat.svg" width="720" alt="Animated Bloch sphere: a qubit state vector spirals between |0⟩, works, and |1⟩, fails, while an orange cat follows it with its eyes. The caption reads |code⟩ = α|works⟩ + β|fails⟩: works and fails simultaneously.">

[![Website](https://img.shields.io/badge/arcelabs.com-2563EB?style=for-the-badge)](https://arcelabs.com)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-2563EB?style=for-the-badge)](https://www.linkedin.com/in/kevarce/)
[![Kaggle](https://img.shields.io/badge/Kaggle-DC2626?style=for-the-badge)](https://www.kaggle.com/kevarce)
[![ORCID](https://img.shields.io/badge/ORCID-DC2626?style=for-the-badge)](https://orcid.org/0000-0003-3453-6551)

</div>

**I build cloud backends that have to stay up, and small sharp tools for the things that annoy me on the way there.**

By day that means the backend of TELUS SmartHome+. On my own time I've shipped a free quantum computing curriculum that draws thousands of visits a month, a finished pre-registered astrophysics study, and developer tools on npm, crates.io and Reddit's app directory.

## Day job

**AI Native Engineer at TELUS Digital**, on the backend of **TELUS SmartHome+**, a production IoT platform.

- I build and operate its cloud services: TypeScript on AWS with CDK, Lambda and DynamoDB.
- Test automation for regression and progression, plus an on-call rotation that occasionally disagrees with my sleep schedule.
- LLM work, done agent-first: user stories and a technical spec exist before anything gets delegated.

## Featured work

### 😺 [Quantum Meowchanics](https://quantum-meowchanics.com/)

Quantum computing from first principles to AWS Braket: a free, university-level curriculum, plus the offline-first learning app I built to serve it. I'm its creator and maintainer.

- **61 of 127 lessons live** across 8 terms, with quizzes, spaced-repetition flashcards and runnable Python. No account needed.
- **About 7,900 visits and 9,800 pageviews in the last 30 days** (Cloudflare Web Analytics, December 2026).
- `Angular` `KaTeX` `Python` `AWS Braket`, shipped as a prerendered PWA.

### 🔭 [ExoNotes](https://github.com/KevinArce/ExoNotes)

A pre-registered study: do the free-text notes astronomers write on TESS planet candidates carry signal that the numeric catalogue columns don't?

- **Finished and published** ([results](https://github.com/KevinArce/ExoNotes/blob/master/RESULTS.md), [DOI](https://doi.org/10.5281/zenodo.22866246)). On 1,482 labelled candidates the notes add **+0.043 AUC** (95% CI +0.032 to +0.055), 5.3× the effect the study was powered to detect.
- **Honest about the misses:** my pre-registered prediction of a null result was wrong, and the effect did not transfer to Kepler. Both are in the write-up.
- `Python` `Gradient boosting` `Grouped cross-validation`, for about $1.61 in total model spend.

### 🥟 [create-bun-api](https://github.com/KevinArce/create-bun-api)

`bun create bun-api my-api` gives you a working Bun + Elysia API with SQLite, JWT auth and OpenAPI docs, and a `verify` script that proves it runs. My most-starred repo.

- **Made for coding agents:** every project ships `AGENTS.md` and Agent Skills, and the CLI has a non-interactive JSON mode with documented exit codes.
- **Second life of an older tool:** it replaces my Rust crate [bun-cli](https://crates.io/crates/bun-cli), retired after 5,000+ downloads on crates.io.
- `TypeScript` `Bun` `Elysia`, published on [npm](https://www.npmjs.com/package/create-bun-api).

## Things I built because they annoyed me

- **[BreakPoint](https://github.com/KevinArce/BreakPoint)**: a GitHub App that fails your PR when you quietly break your own API. It diffs the OpenAPI schemas of the PR and the base branch, then checks that your version bump matches the size of the damage.
- **[Botditor](https://github.com/KevinArce/botditor)**: a Reddit moderation bot, [live in Reddit's app directory](https://developers.reddit.com/apps/botditor). It scores each new comment for toxicity, spam and bot-likelihood with Gemini plus zero-cost heuristics, then removes, reports or leaves it, by thresholds the mods set.
- **[Envinator](https://github.com/KevinArce/envinator)**: *"Come with me if you want to deploy."* `npx envinator-cli` walks your AST with ts-morph, finds every `process.env` you forgot to document, and asks until your `.env` is complete. 1,000+ downloads on [npm](https://www.npmjs.com/package/envinator-cli).
- **[ghostforge](https://github.com/KevinArce/ghostforge)**: my entire macOS terminal in one `install.sh`. Ghostty, Starship and a Catppuccin theme that follows the system. Backs up your `.zshrc` before it touches a thing.
- **[SVX](https://github.com/KevinArce/SVX)**: a bilingual walking guide and interactive 3D tour of San Salvador's historic centre, built with Astro, Three.js and Preact. [See it live](https://svx.kevinarce.workers.dev/).

## Also on the record

- 🎓 **Computer Science Engineer**, Universidad Francisco Gavidia, by way of Mathematics and Physics. Now doing the **MSc in Quantum Computing** at Universidad Internacional de La Rioja.
- 🤟 **[LESSA](https://www.kaggle.com/datasets/kevarce/lenguaje-de-seas-de-el-salvador-lessa)**: an open image dataset of Salvadoran Sign Language that I built because I couldn't find one. 5,800+ views and 350+ downloads on Kaggle.
- 🎧 **[Merged upstream](https://github.com/elegos/Linux-Arctis-Manager/pull/7)**: chased a headset pairing bug down to the USB layer of Linux-Arctis-Manager, an open-source SteelSeries driver with 240 stars, and fixed it there.
- 🎤 **TEDx speaker** at UTEC, El Salvador, on writing science fiction and fantasy. Not one slide about code.
- 🚀 **NASA Space Apps Challenge** participant in 2021, and ad-honorem **researcher** at UFG's Centro de Modelaje Matemático.
- ♟️ Chess, mostly as a structured way to lose to strangers on the internet.

<details>
<summary><b>The full toolbox</b>, for the curious and the keyword-searching</summary>

<br>

**Languages:** TypeScript · JavaScript · Python · Rust · Dart · Shell

**Backend:** Node.js (Express, NestJS) · Bun (Elysia) · FastAPI · Flask

**Frontend and mobile:** Angular · Astro · Preact · Flutter

**Cloud and infra:** AWS (CDK, Lambda, DynamoDB, EC2, S3, SES, CloudWatch) · Cloudflare Workers · Docker · Kubernetes · GitHub Actions · Turborepo

**Data:** PostgreSQL · MySQL · MariaDB · MongoDB · Redis · DynamoDB · Firebase

**LLMs and agents:** Gemini · OpenAI · Llama 2 on Workers AI · Copilot · Jules · typed agent workflow graphs

**ML and quantum:** scikit-learn · Jupyter · gradient boosting · AWS Braket SDK

**Observability and testing:** Sentry · Prometheus · PagerDuty · Jest · Vitest

**Ways of working:** Agile / Scrum / Kanban · trunk-adjacent PR flow · specs before agents

</details>

<br>

<div align="center">

**If you read this far, you're the kind of person who reads READMEs.**<br>
I like trading ideas about quantum computing, backends that stay up, and whatever you're building. [Say hi on LinkedIn](https://www.linkedin.com/in/kevarce/).

[![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-C2410C?style=for-the-badge&logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/kevarce)

</div>
