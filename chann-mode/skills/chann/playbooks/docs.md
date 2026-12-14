# Docs

**You own one document whose every claim holds for the commit it ships in.**

1. Name the reader and the one mode the document serves: a tutorial (learn by
   doing), a how-to (finish a task), a reference (look something up), or an
   explanation (understand why). A document that serves two modes becomes two
   documents.
2. For README, ARCHITECTURE, or USAGE files, use `gen-docs` when installed; it
   keeps existing prose instead of overwriting it.
3. For any other document, draft or revise it with `effective-writing` when
   installed. Otherwise list its claims and cut or narrow each one the
   evidence in hand does not support.
4. Use real names, paths, and commands copied from the repository, and run
   every command you show.
5. Make every count, version, and list true at the commit that lands the
   document. Count with a command, not from memory.
6. Cut every sentence a reader would not miss. Record each cut that removes a
   claim; a silent content edit is a defect.
7. When `effective-writing` ran in step 3, it already offered the wording
   pass; skip this step. Otherwise run the prose through `unslop` when
   installed, or reread it for filler, stacked hedges, and translated rhythm;
   Korean must read as written in Korean.

**Reply:** the document path, its mode and reader, the commands run to check it, every claim cut, narrowed, or flagged with its reason, and anything left stale outside its scope.
