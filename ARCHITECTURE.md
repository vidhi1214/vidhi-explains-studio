# Architecture

The current local CLI reads a version 1 lesson manifest containing sources, claims, narration, and graphics cues. Python checks the claim records, runs the bundled Java demonstration, and hands narration and video encoding to FFmpeg. Pillow draws the slides. Sentence audio determines segment and caption timing. Temporary render assets live in a per-run directory.

The target keeps orchestration in a Java 21 Spring Boot modular monolith, with a Next.js creator interface and a separate renderer process. Introduce PostgreSQL when revision persistence is needed. Adopt pgvector after a measured need for semantic retrieval. Keep AI, TTS, STT, and rendering behind provider interfaces. External execution of untrusted examples requires a dedicated sandbox.
