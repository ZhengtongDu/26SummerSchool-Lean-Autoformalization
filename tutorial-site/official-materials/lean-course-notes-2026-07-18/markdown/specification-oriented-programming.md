<div class="content" role="main">

<div class="chapter">

# Specification-Oriented Programming in Lean: An Algebraic JSON Verifier

Build JSON decoders from a small algebraic schema language and local refinement properties.

</div>

<div class="section">

## About This Book

We build one Lean project step-by-step. We begin with a trusted registration domain and a direct verifier for exactly one JSON specification. Each later stage isolates a piece of repetition or a missing guarantee, then introduces only the abstraction needed to address it.

The direct decoder first becomes a small verification computation that reads one JSON value and may fail. Next, a typed primitive schema records the Lean value each successful JSON check constructs. Then, closed records construct nested products; local properties refine strings and natural numbers. Later, arrays contain repeated values and variants have constructors. The completed package compiles a schema into a JSON decoder that constructs a typed value, with every design choice motivated by the stage before it.

</div>

<div class="section">

## Chapters

<div class="toc-grid">

<a href="specification-oriented-programming/chapters/01-typed-registration.md" class="toc-card"><span>Chapter 1</span><strong>Stage 1: The Typed Registration Domain</strong></a>

State the registration data and its internal invariants before accepting JSON.

<a href="specification-oriented-programming/chapters/02-fixed-registration.md" class="toc-card"><span>Chapter 2</span><strong>Stage 2: A Fixed Registration Decoder</strong></a>

Decode exactly one registration JSON shape into a trusted Lean value.

<a href="specification-oriented-programming/chapters/03-verification-monad.md" class="toc-card"><span>Chapter 3</span><strong>Stage 3: A Verification Monad</strong></a>

Express the fixed registration decoder as a computation that reads JSON and may fail.

<a href="specification-oriented-programming/chapters/04-schema-language.md" class="toc-card"><span>Chapter 4</span><strong>Stage 4: A Typed Primitive Schema</strong></a>

Describe primitive JSON shapes together with the Lean values their verifiers construct.

<a href="specification-oriented-programming/chapters/05-records.md" class="toc-card"><span>Chapter 5</span><strong>Stage 5: Closed Required Records</strong></a>

Build closed JSON objects from an inductive sequence of required fields.

<a href="specification-oriented-programming/chapters/06-tagged-unions.md" class="toc-card"><span>Chapter 6</span><strong>Stage 6: Tagged Unions</strong></a>

Describe tagged JSON alternatives and decode their payloads into nested sums.

<a href="specification-oriented-programming/chapters/07-primitive-properties.md" class="toc-card"><span>Chapter 7</span><strong>Stage 7: Primitive Properties</strong></a>

Refine primitive string and natural schemas with Boolean predicates.

<a href="specification-oriented-programming/chapters/08-arrays.md" class="toc-card"><span>Chapter 8</span><strong>Stage 8: Homogeneous Arrays</strong></a>

Decode JSON arrays whose items all satisfy one schema.

<a href="specification-oriented-programming/chapters/09-meta-schema.md" class="toc-card"><span>Chapter 9</span><strong>Stage 9: Generating Schemas from Structures</strong></a>

Reflect a simple Lean structure into a closed JSON schema.

<a href="specification-oriented-programming/chapters/10-nested-types.md" class="toc-card"><span>Chapter 10</span><strong>Stage 10: Nested Structures and Inductives</strong></a>

Generate schemas recursively for nested structures and inductive choices.

</div>

</div>

<a href="specification-oriented-programming/chapters/01-typed-registration.md" class="next">Start: Stage 1: typed registration</a>

</div>
