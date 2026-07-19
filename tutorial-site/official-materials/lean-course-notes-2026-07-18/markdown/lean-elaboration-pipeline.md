<div class="content" role="main">

<div class="chapter">

# The Journey of Source Text: An Overview of the Lean Elaboration Pipeline

Follow source text through parsing, command elaboration, term elaboration, MetaM, CoreM, and Expr construction.

</div>

<div class="section">

## What we will follow

We will keep one small declaration in view and ask what Lean is holding at each point. At first there is only source text. Then there is parsed `Syntax`. Command elaboration updates the environment, term elaboration turns a term into `Expr`, and the meta layer supplies the type-theoretic work needed along the way.

The monad map is useful because it names the contexts where those changes happen. It is not a route planner to memorize. It is a way to notice which information is available, which state is being changed, and why elaboration needs more structure than ordinary parsing.

<div class="box note">

<div class="term">

**Example**`def double (x : Nat) := x * 2`

</div>

<div class="term">

**Route**source text, command `Syntax`,`CommandElabM`, `TermElabM`,`MetaM` and `CoreM` services, final`Lean.Expr`.

</div>

</div>

</div>

<div class="section">

## The map nearby

We will use this diagram as a compact reference for the monads that appear in the notes. The main path we care about is the one where parsed source reaches command and term elaboration; the other nodes explain what services are available around that path.

<figure class="github-monad-map">
<div class="github-monad-map-scroll">
<div class="github-monad-map-loading" role="status">
Rendering the GitHub monad map...
</div>
</div>
<figcaption>The map is the Mermaid graph from the <a href="https://github.com/leanprover-community/mathlib4/wiki/Monad-map">mathlib Monad map wiki</a>. Solid arrows are monad lifts; dotted arrows are explicit run or conversion functions.</figcaption>
</figure>

</div>

<div class="section">

## Chapters

<div class="toc-grid">

<a href="lean-elaboration-pipeline/chapters/01-monad-transformers.md" class="toc-card"><span>Chapter 1</span><strong>Preliminary: monad transformers</strong></a><a href="lean-elaboration-pipeline/chapters/02-core-objects.md" class="toc-card"><span>Chapter 2</span><strong>Important objects: Syntax, terms, environments, and Expr</strong></a><a href="lean-elaboration-pipeline/chapters/03-source-journey.md" class="toc-card"><span>Chapter 3</span><strong>The journey of source text</strong></a><a href="lean-elaboration-pipeline/chapters/04-local-probes.md" class="toc-card"><span>Chapter 4</span><strong>Local probes: parsing and expressions</strong></a><a href="lean-elaboration-pipeline/chapters/05-parsing.md" class="toc-card"><span>Chapter 5</span><strong>Parsing: text becomes command Syntax</strong></a><a href="lean-elaboration-pipeline/chapters/06-command-elaboration.md" class="toc-card"><span>Chapter 6</span><strong>Command elaboration: declarations change the environment</strong></a><a href="lean-elaboration-pipeline/chapters/07-term-elaboration.md" class="toc-card"><span>Chapter 7</span><strong>Term elaboration: Syntax becomes Expr</strong></a><a href="lean-elaboration-pipeline/chapters/08-meta-core.md" class="toc-card"><span>Chapter 8</span><strong>MetaM and CoreM: services used by the elaborator</strong></a><a href="lean-elaboration-pipeline/chapters/09-tactic.md" class="toc-card"><span>Chapter 9</span><strong>TacticM: proof goals as elaboration state</strong></a><a href="lean-elaboration-pipeline/chapters/10-wrapping-up.md" class="toc-card"><span>Chapter 10</span><strong>Wrapping up: what lies beyond this path</strong></a>

</div>

</div>

<a href="lean-elaboration-pipeline/chapters/01-monad-transformers.md" class="next">Start: Preliminary: monad transformers</a>

</div>
