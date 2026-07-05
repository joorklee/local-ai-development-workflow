# spec-forge

A spec-driven planning pipeline (Spec Kit fork) that stops before code generation, plus a
panel-of-critics review system. Planning runs on Claude Opus; per-function implementation
runs on local Qwen via Pi; merge review runs a Qwen/Gemini/Opus jury with an Opus
coordinator.

Start with **IMPLEMENTATION.md**. The reusable core is **.specify/memory/constitution.md**.
