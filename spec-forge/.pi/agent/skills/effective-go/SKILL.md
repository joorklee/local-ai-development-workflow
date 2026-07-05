---
name: effective-go
description: >-
  Authoritative reference for writing clear, idiomatic Go, sourced from the official
  "Effective Go" document and split into a navigable, category-organized set of markdown
  files. Use this skill whenever the user is writing, reviewing, refactoring, or explaining
  Go code and a question touches Go idioms, conventions, or the "right" way to do something
  in Go — naming (packages, getters, interfaces, MixedCaps), formatting/gofmt, control flow
  (if/for/switch/type switch), functions (multiple returns, named results, defer), data
  (new vs make, slices, maps, arrays, composite literals, append, fmt printing), constants
  and iota, init, methods and receivers, interfaces and type assertions, embedding, the
  blank identifier, concurrency (goroutines, channels, select, parallelization), and errors
  (error values, panic, recover). Trigger it even when the user doesn't say "Effective Go"
  by name — any "is this idiomatic Go?", "what's the Go convention for X", "how should I
  structure this Go code", or Go code-review request should consult this skill. Prefer it
  over answering Go-style questions from memory, and cite the specific reference file used.
---

# Effective Go

This skill packages the official **Effective Go** guide as a set of focused, category-organized markdown references. It is the source of truth for Go idioms and conventions in this skill — consult it instead of relying on memory when a Go question concerns the idiomatic or conventional way to do something.

> Scope note: Effective Go was written for Go's 2009 release and is not actively updated. It remains an excellent guide to the **core language and idioms**, but it predates and does not cover generics or modules. For those, fall back to current sources (the language spec, `go.dev` docs, release notes). Everything in these references reflects the original document faithfully.

## How to use this skill

1. **Identify the topic** the user's Go question touches (naming, slices, defer, channels, errors, etc.).
2. **Find the matching category** in the index below and read only the specific reference file(s) that apply — the files are small and self-contained, so pull just what you need rather than loading everything (progressive disclosure).
3. **Ground your answer** in that file. Follow its guidance and reuse its code idioms. When it's helpful, tell the user which reference the guidance came from (e.g. `references/data/slices.md`).
4. **For code review**, map each issue to the relevant reference and prefer the idiom shown there over alternatives.
5. If a question involves **generics or modules**, say so explicitly and treat Effective Go as background only, since it predates both.

All reference files live under `references/<category>/`. Each begins with an `#` heading matching its topic in the original document and contains the prose plus runnable Go examples (fenced as ```go). Code that the original pulled from external sample programs (`ByteSize`, the QR web server, the sequence sorter, the unused-import demos) has been inlined so every example is complete.

## Reference index

### Foundations  — `references/foundations/`

- **`introduction.md`** — What Effective Go is, who it's for, and where to find runnable examples.
- **`formatting.md`** — gofmt and standard formatting: tabs, line length, parentheses, alignment.
- **`commentary.md`** — Comment style: `/* */` vs `//`, and how doc comments become package docs.
- **`semicolons.md`** — The lexer's automatic semicolon insertion rules and why brace placement matters.

### Naming  — `references/naming/`

- **`overview.md`** — Why naming matters in Go and what the naming conventions govern.
- **`package-names.md`** — Choosing short, lower-case package names and avoiding stutter (e.g. `bufio.Reader`).
- **`getters.md`** — Idiomatic accessors: `Owner()`/`SetOwner()`, never `GetOwner`.
- **`interface-names.md`** — The one-method-interface `-er` convention (`Reader`, `Writer`, `Stringer`).
- **`mixedcaps.md`** — Use MixedCaps / mixedCaps, not underscores, for multiword names.

### Control Structures  — `references/control-structures/`

- **`overview.md`** — Overview of Go's control structures and how they differ from C.
- **`if.md`** — `if` with initializers, mandatory braces, and omitting `else` after returns.
- **`redeclaration-and-reassignment.md`** — How `:=` can redeclare when at least one new variable is on the left.
- **`for.md`** — The unified `for` loop, `range` over slices/maps/strings, and looping idioms.
- **`switch.md`** — Expression-less `switch`, comma cases, no fall-through, break to labels.
- **`type-switch.md`** — `switch v := i.(type)` to discriminate an interface's dynamic type.

### Functions  — `references/functions/`

- **`multiple-return-values.md`** — Returning multiple values, e.g. result-plus-error, and avoiding in-band errors.
- **`named-result-parameters.md`** — Naming return parameters for documentation and bare `return`.
- **`defer.md`** — `defer` for cleanup, LIFO ordering, and argument evaluation timing.

### Data  — `references/data/`

- **`allocation-with-new.md`** — `new(T)` zeroes memory and returns `*T`; designing useful zero values.
- **`composite-literals.md`** — Composite literals for structs, arrays, slices, and maps; returning `&T{...}`.
- **`allocation-with-make.md`** — `make` for slices, maps, and channels, and how it differs from `new`.
- **`arrays.md`** — Value semantics of arrays and when to use them versus slices.
- **`slices.md`** — Slices as references over arrays: length, capacity, append, and reslicing.
- **`two-dimensional-slices.md`** — Building 2D slices via slice-of-slices, with one-alloc vs per-row tradeoffs.
- **`maps.md`** — Maps: construction, the comma-ok idiom, deletion, and using structs as keys.
- **`printing.md`** — The `fmt` package: `Printf`/`Println`, verbs, `%v`/`%+v`/`%#v`, and `Stringer`.
- **`append.md`** — The built-in `append`, growth behavior, and spreading with `slice...`.

### Initialization  — `references/initialization/`

- **`overview.md`** — How Go initialization compares to C/C++ and what the section covers.
- **`constants.md`** — Compile-time constants, `iota` enumerations, and typed constant methods.
- **`variables.md`** — Package-level variable initialization with expression initializers.
- **`init-function.md`** — The `init` function for setup and verifying program state at startup.

### Methods & Interfaces  — `references/methods-and-interfaces/`

- **`pointers-vs-values.md`** — Value vs pointer receivers and the method-set rules that follow.
- **`interfaces.md`** — Implicit interface satisfaction and small-interface design.
- **`conversions.md`** — Type conversions between compatible types (e.g. `[]byte` and `string`).
- **`interface-conversions-and-type-assertions.md`** — Type assertions `x.(T)`, the comma-ok form, and safe dynamic-type extraction.
- **`generality.md`** — Exporting interfaces vs concrete types and designing for generality.
- **`interfaces-and-methods.md`** — Attaching methods to any type so values satisfy interfaces (e.g. `http.Handler`).
- **`embedding.md`** — Struct and interface embedding for composition instead of inheritance.

### The Blank Identifier  — `references/blank-identifier/`

- **`overview.md`** — What the blank identifier `_` is and where it's used.
- **`multiple-assignment.md`** — Discarding unwanted return values in multi-assignment with `_`.
- **`unused-imports-and-variables.md`** — Silencing unused-import/variable errors during development with `_`.
- **`import-for-side-effect.md`** — Blank imports (`import _ "pkg"`) to run a package's `init` for side effects.
- **`interface-checks.md`** — Static interface-satisfaction checks via `var _ Iface = (*T)(nil)`.

### Concurrency  — `references/concurrency/`

- **`share-by-communicating.md`** — The core mantra: share memory by communicating, not the reverse.
- **`goroutines.md`** — What goroutines are, the `go` keyword, and their lightweight scheduling.
- **`channels.md`** — Channels for synchronization and communication; buffered vs unbuffered.
- **`channels-of-channels.md`** — Passing channels over channels to build request/reply and demux patterns.
- **`parallelization.md`** — Fanning work across CPUs and coordinating completion with channels.
- **`leaky-buffer.md`** — A free-list buffer pool built with a buffered channel and `select`.

### Errors  — `references/errors/`

- **`error-handling.md`** — The `error` interface, error strings, and inspecting typed errors like `PathError`.
- **`panic.md`** — `panic` for unrecoverable errors and when it's appropriate.
- **`recover.md`** — `recover` inside deferred functions to regain control and convert panics to errors.

### A Web Server (Complete Example)  — `references/web-server/`

- **`web-server.md`** — A complete worked example: a QR-code web server tying the idioms together.
