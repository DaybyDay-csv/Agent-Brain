# Assistant package

This package implements three review cycles over private Git memory. Git is durable shared memory; owner-only SQLite is local execution state; n8n is an optional scheduler; a configured provider analyzes untrusted evidence; a restricted writer applies only explicit evening approval.

Start with `RUNTIME.md`, `../../docs/getting-started.md` and `../../docs/tutorial.md`. Use `config.example.json` for a no-cost source inventory or `config.simulated.json` for the complete no-cost synthetic flow. Neither enables paid calls, Git writes or messages. Recovery is covered in `../../docs/recovery.md`; the offline benchmark in `../../benchmarks/README.md`; release and upgrade steps in `../../docs/release.md`.

`contracts.json` describes current report and data shapes. `tareas.json` distinguishes implemented offline work from live and seven-day rollout gates. `PRUEBAS.md` explains acceptance. `HARDENING.md`, `SOURCES.md`, `RECONCILIATION.md`, `WHATSAPP.md` and `WEBHOOK.md` cover their respective boundaries.

The standard library is the only Python dependency. Keep configuration, credentials and state outside both public and private checkouts.
