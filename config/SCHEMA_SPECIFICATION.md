# Schema System Specification

## Overview

The schema system defines how YAML files are parsed, validated, and transformed into a relational database structure. It provides a declarative way to specify the structure of configuration data, handling everything from simple key-value pairs to complex nested hierarchies with composite keys.

## Governing Invariants (read first)

These properties govern every validator and post-hook. Violate them and your check will be wrong in composed/multi-file projects even when it passes on a single file. Read this section before deciding where any new validation belongs.

- **Validation is scope-based, not global.** By default, a reference is resolved by walking the include chain of the *referring row's own context file* (`lookupInScope`, `validateForeignKey` in `processYaml.py`), with `_a2csystem` as an implicit fallback. Omit `scope` to select this behavior; `scope: yamlFile` is not a supported alias. Two rows in files that do not include each other are mutually invisible to scoped lookup. The explicit `scope: global` validator and the internal `_global` sentinel deliberately walk every loaded context. Global validation is architecturally undesirable because it discards include-chain isolation; adding or retaining `scope: global` requires explicit architect signoff. `scope: project` is the third and narrower option: a direct hit in the referring row's owning project's bucket, used only for `projectScope` sections (see the `projectScope` table attribute and `_validate`).
- **A successful foreign key proves that its target row was already parsed; it does not schedule parsing.** Files are processed in include-dependency order, then sections and rows in authored YAML order. `_validate: section:` resolves inline and reports an error when the target is not yet visible. A later `_post` hook may rely on the successfully resolved target row being complete, but it must not assume that every row in the target section has been parsed. For example, the `parameters.block` foreign key guarantees that the resolved block row and its nested params are available when a variant-row hook runs, provided the block definition was authored in an earlier-processed file, section, or row.
- **Use a project-wide pass only when a row hook cannot express the invariant or cannot be given a reliable dependency.** The canonical case is a check whose input rows can sit anywhere in the referring file's own section order, so a per-row hook firing mid-parse of that file cannot rely on every input having been parsed yet (`validateBlockParamScopeUniqueness`: a block param's name must resolve to exactly one visible ipParameters constant across the block's own file and every file it includes; a `blocks:` section authored above the file's own `ipParameters:` section leaves that section unparsed when a per-row hook on the block would fire). Run such passes from `projectCreate` after `processYamls()`. Whenever a pass resolves references, resolve them in each row's own scope via `lookupInScope`; do not treat all context buckets as one namespace. A check concerning one row and a target guaranteed by that row's successful FK normally belongs in `_validate` or `_post` (see `_post_validateVariantParameterCompleteness`).

## Core Concepts

### 1. YAML Anchors vs Database Keys

**Critical Distinction**: The schema system separates two concepts that are often conflated:

- **YAML Anchor**: The key used in the YAML file structure (e.g., `status:` in YAML)
- **Database Key**: The unique identifier used in the database table (may be composite)

For top-level tables, these are usually the same. For nested tables (especially collapsed ones), they may differ:

```yaml
# YAML Structure
modports:
  src:           # <- YAML anchor: "src"
    inputs: [data]
    outputs: []
```

```
# Database Structure (for collapsed nested table)
interface_typemodportmodportGroup = "statussrcinputs"               # <- Storage key
interface_typemodportmodportGroupKey = "statussrcinputs/_a2csystem" # <- Qualified storage key
modportGroup = "inputs"                                            # <- YAML anchor
```

### 2. Table Types

#### Top-Level Tables
- Defined at the root level of schema.yaml
- Each entry becomes a row in a database table
- Example: `blocks`, `interfaces`, `constants`

#### Nested Tables (Sub-tables)
- Defined within a parent table using dict-type fields
- Table name is `parentTable + field_name` (e.g., `blocksparams`)
- Inherit parent's key as `outerkey` field
- Can be further nested (e.g., `interface_defsmodportsmodportGroups`)

#### Collapsed Tables
- Marked with `collapsed` attribute
- YAML structure is "flattened" - nested data appears at the same level as parent
- Require special handling for keys (see `anchor` field type)
- Used when YAML readability requires inline nesting but logical structure is flat
- Use `collapsed` when there is only one thing inside the table to reove the need for an additional 
level of hierarchy

### 3. Automated Key Building

The schema system automatically manages keys for nested tables, eliminating the need for manual parent key tracking.

#### Parent Key Chain

When the schema is validated, the system automatically derives a `parent_key_chain` for each nested table. This chain contains the unqualified key field names from all ancestor tables.

**Example**: For the 3-level nesting `interface_defs → modports → modportGroups`:
- `interface_defs`: `parent_key_chain = []` (top-level)
- `modports`: `parent_key_chain = ['interface_type']` (parent is interface_defs)
- `modportGroups`: `parent_key_chain = ['interface_type', 'modport']` (grandparent + parent)

#### Parent Storage Key Field

Each nested table tracks its immediate parent's storage key field via `parent_storage_key_field`. This enables efficient lookups during database loading.

**Example**: For `modportGroups` nested under `modports`:
- `parent_storage_key_field = 'interface_typemodport'`
- `interface_typemodportKey` contains the qualified parent storage key, such as
  `statussrc/_a2csystem`

#### Automatic Field Generation

During schema validation, the system automatically creates necessary fields:

1. **Key Fields**: For simple keys, creates `{field}` (anchor) and `{field}Key` (qualified key)
2. **Outer Fields**: For nested tables, automatically adds parent key fields marked as `outer`
3. **Qualified Keys**: Automatically creates `{field}Key` fields with context appended

**Example**: When defining `modports` with key `modport`:
- System creates: `modport` (anchor field)
- System creates: `modportKey` (qualified anchor field, such as `src/_a2csystem`)
- System creates: `interface_typemodport` (storage key, such as `apbsrc`)
- System creates: `interface_typemodportKey` (qualified storage key, such as `apbsrc/_a2csystem`)
- Child tables automatically inherit: `modport` (as outer field)

#### Key Composition

Keys are built hierarchically. Component values are concatenated directly with
**no separator**. Qualification then appends one `/` delimiter followed by the
context string verbatim:

- **Anchor**: Simple value (e.g., `'inputs'`)
- **Storage Key**: Parent storage key + anchor (e.g., `'apbsrcinputs'`)
- **Qualified Key**: Storage key + `/` + context (e.g., `'apbsrcinputs/_a2csystem'`)

The context is commonly a YAML filename or path and may itself contain `/`.
Therefore, a qualified key may contain multiple slashes; only the first slash
after the delimiter-free storage key is added by key qualification. Do not
infer component boundaries by splitting a qualified key.

**Not**: `'apb/src/inputs/_a2csystem'` ❌ — those first two slashes incorrectly
separate storage-key components.

## Field Types

Field types define how values are processed, validated, and stored.

### Key-Related Types

#### `key`
- **Purpose**: Primary key for this table entry
- **Source**: From YAML anchor 
- **Behavior**: 
  - If anchor is provided, uses it directly
  - If composite key defined via `_key` directive, constructs from multiple fields
  - Automatically creates `{field}Key` field with context: `{key}/{yamlFile}`
- **Example**:
```yaml
blocks:
  block: key  # Uses YAML anchor as key
```

#### `anchor`
- **Purpose**: Explicitly captures the YAML anchor value
- **Source**: From YAML structure (the key name in the YAML dict)
- **Behavior**: Stores the raw anchor without modification
- **Use Case**: Collapsed tables where anchor differs from database key
- **Example**:
```yaml
modportGroups:
  _attribs: [collapsed, multiple]
  modportGroup: anchor  # Captures "inputs"/"outputs" from YAML
  modportGroupId:       # Composite key for database
    _key:
      modport: outerkey
      modportGroup: anchor
```

#### `contextKey`
- **Purpose**: Stores a pre-populated qualified key with context
- **Source**: Automatically populated immediately after processing the corresponding `key`, `anchor`, or `listkey` field
- **Format**: `{key_value}/{yamlFile}` (e.g., `status/_a2csystem`)
- **Processing**:
  - When a `key` field is processed, its corresponding `{field}Key` is immediately populated
  - When an `anchor` field is processed, its corresponding `{field}Key` is immediately populated
  - When a `listkey` field is processed, its corresponding `{field}Key` is immediately populated
  - The `contextKey` handler validates that the field was pre-populated (fail-fast error if missing)
- **Error Handling**: If `contextKey` field is not pre-populated, throws explicit error indicating a bug in processYaml
- **Example**: 
  - Field `block: key` → automatically creates `blockKey` = `{block_value}/{yamlFile}`
  - Field `modport: anchor` → automatically creates `modportKey` = `{modport_value}/{yamlFile}`

#### `outerkey`
- **Purpose**: Reference parent table's key field in nested tables
- **Source**: Copied from parent's corresponding field
- **Behavior**: Maintains hierarchical relationship
- **Example**:
```yaml
modports:
  interface_type: outerkey  # Gets value from parent interface_defs entry
```

#### `listkey`
- **Purpose**: For `singleEntryList` items - the list value becomes the key
- **Source**: The entire item value from the list
- **Example**:
```yaml
# YAML: parameters: [width, height]
# Stored as: {parameter: 'width'}, {parameter: 'height'}
```

### Value Types

#### `required`
- **Purpose**: Field must be present in YAML
- **Validation**: Error if missing
- **Source**: Direct from YAML item data

#### `optional`
- **Purpose**: Field may be omitted in YAML
- **Default**: Empty string "" (unless `optionalDefault` specified in schema)
- **Source**: From YAML item data or default value
- **Unstated versus false**: `optional()` with no default keeps "" for an unstated field and skips its validator, so a bool field can tell "not set" from an authored `false`. `interfaces.backpressure` and `blocks.ports.backpressure` use this with `_validate: values: [true, false]`. An unset interfaces entry falls back to its interface type's `backpressure.default`, and an unset port falls back to its interfaces entry.
- **Words or numbers**: `_validate: values:` only matches listed values, so a field that takes either a word or a number has no validator in the schema. The `tandem` field of `connections`, `connectionMaps`, `registers` and `registerConnections` is `optional()`, and `projectCreate.calcTandemStatusPolicy` checks it. That check needs every row of the port, across instances, so it runs as a project-wide pass. On a `registerConnections` row of an `ro` or `ext` register, or the `registers` row that sets its default, the value is the policy of the connected leaf's port: its status output for `ro`, and the value it publishes for firmware to read for `ext`. These persist as config `TANDEMSTATUSPOLICY`, which `getBlockData` returns as `tandemStatusPolicy`. On a `registers` row of an `ro` or `ext` register that no `registerConnections` row connects, every value is accepted and sets how the owning leaf's register-bus tee treats a read data mismatch at that register: `fatal` fails the run, `warn` and a number log and count it, `final` and `off` skip the compare. These persist as config `TANDEMREGISTERREADS`, which `getBlockData` returns as `tandemRegisterReads` with the handler's offsets, sizes and address mask.
- **Number, constant or block parameter**: `blocks.timeouts.value` is `optional`, because `optionalConst` resolves constants and enum members but not the block's `params:`. When given, `projectCreate.validateBlockTimeouts` accepts a positive integer: an unquoted literal, a constant or enum member with such a value, or one of the block's `params:`, which an ipParameters constant in the row's include chain backs. It rejects a quoted number, a fraction, a boolean, zero and a negative number. Left out, the limit belongs to the implementation and `desc` says where it comes from. `blocks.timeouts.count` is `optionalConst()`: left out, the row is one timer, and otherwise it follows the register `count` rules (`_validateFixedCount`), so a constant or an enum member is accepted like a register count. The same pass checks that a row names `clock:` exactly when `timeUnit` is `cycles`, that the clock is one of the block's clocks, the implicit `clk` included, and that the timeout's name is neither `timeoutLocks` nor another name the block's generated class declares.
- **Flag that needs another field**: `blocks.ownsPorts` is `optional(false)`. `true` marks a block that owns its `ports:` list, as a reusable-IP boundary block does, and stops the `make db` warning for a list that only repeats the block's connections. The flag means nothing without `ports:`, and a field validator sees only its own value, so `projectCreate.validateDeclaredPorts` rejects `ownsPorts: true` on a block with no `ports:`.
- **Documentation only**: `blocks.ports.desc` is `optional`. It describes the port in the YAML. No generator or template reads it. The `make db` warning for a `ports:` list that only repeats the connections, which `ownsPorts` silences, ignores it, so a list whose rows add only `desc` still warns.

#### `const`
- **Purpose**: Numeric constant or reference to named constant/enum
- **Behavior**: 
  - Parses numeric values or constant references
  - Creates `{field}Key` field if reference found
- **Validation**: Error if missing

#### `optionalConst`
- **Purpose**: Optional constant field
- **Behavior**: Like `const` but may be omitted
- **Includes**: Can specify default in parentheses: `optionalConst(0)`

#### `typeStruct`
- **Purpose**: Field names either a `types` row or a `structures` row. SystemVerilog and SystemC treat a typedef and a struct interchangeably wherever a type is needed, so this one field type covers both without a second YAML key per site.
- **Spellings**:
  - `typeStruct` (bare): accepts either a `types` row or a `structures` row.
  - `typeStruct(type)`: accepts only a `types` row.
  - `typeStruct(struct)`: accepts only a `structures` row.
  - `typeStruct(field, <sibling>)`: accepts whichever kind(s) the named `<sibling>` field's own value picks at resolution time. `<sibling>` must be declared in the *same section*, *before* this field (schema declaration order is the field-processing order); a forward reference, a nonexistent sibling, or a sibling whose field type stores no value in the row (`ignore`) is a schema validation error naming both fields. A sibling that is present but holds no value on a given row (an omitted `const`, `param` or `eval` under continue-on-error) is reported for that row. The sibling's value must itself be `type`, `struct`, or `typeStruct`, resolved through the same mode vocabulary as the constant spellings.
  - Any other parenthesised argument is a schema validation error naming the field and the accepted spellings (`struct`, `type`, `field, <sibling>`).
  - The mode vocabulary (`type` / `struct` / `typeStruct` -> accepted kinds) is declared exactly once, in `schema.py::Schema.typeStructKindsForMode`. The constant-spelling parser and `processSimple`'s `typeStruct(field, <sibling>)` resolution both call it; neither keeps its own copy of the mapping.
- **Behavior**:
  - The field is required.
  - Resolves `lookupInScope` against whichever of `types`/`structures` the resolved kinds allow (`lookupInScope('types', yamlFile, name)` and/or `lookupInScope('structures', yamlFile, name)`), in the row's own file scope (its include chain, plus the `_a2csystem` fallback).
  - Exactly one allowed hit: stores `{field}` (the name as written), `{field}Key` (`name/qualification`), and `{field}Kind` (`'types'` or `'structures'`).
  - A hit in a section the resolved kinds do not allow: error naming the file, line, section, key, field, the accepted kind, and the name, e.g. "field X accepts only a type; 'name' is a structure (in \<context\>)".
  - No hit anywhere: error naming the file, line, section, key, field, and the name, saying it is neither a type nor a structure visible from that file.
  - More than one allowed hit (only reachable when the resolved kinds allow both, i.e. bare `typeStruct` or a sibling whose value is `typeStruct`): error naming the file, line, section, key, and field, saying the name is ambiguous between a type and a structure and one must be renamed. (Such a pair already collides as two same-named `typedef`s in one generated SV package, so nothing legitimate is lost by rejecting it here instead.)
- **Consuming it**: `projectOpen.datatypeRef(kind, key)` is the one sanctioned way to dereference `{field}Kind`/`{field}Key`. It returns the resolved row plus `name`, `context`, `isParameterizable`, and `width` (the resolved bit width - a structures row's own `width` column for `kind: 'structures'`, `resolveTypeWidth(row)` for `kind: 'types'`, since a types row's `width` column holds the raw authored token, not a resolved integer). Do not read `self.data['types']`/`self.data['structures']` directly for a typeStruct field.
- **Not a foreign key**: unlike `_validate: section:`, a typeStruct field is not `is_foreign_key` and does not participate in combo-key sourcing or the Foreign-Key Invariants below; both targets are fixed and already required to be flat with a known storage key.
- **Worked example**: `interfaces.structures.structure` is declared `typeStruct(field, parameterDatatype)`. `parameterDatatype` is an `auto(interfaceParameterDatatype)` sibling declared just before it, which looks up the interface's own definition (via the `interfaceType: outer` field declared before that) and returns the datatype (`struct`, `type`, or `typeStruct`) that `structureType` names as a parameter. `structure:` then resolves against exactly the kind(s) that datatype allows, and a mismatch (for example a `type` bound to a `struct`-only parameter) is reported by the typeStruct primitive itself, not by a separate post hook.

#### `eval`
- **Purpose**: Computed value from expression or direct field
- **Source**: Either named field if present, or 'eval' field with expression
- **Supports**: An integer SystemVerilog constant expression with `$NAME` references, parsed by `pysrc/evalExpr.py`. Each `$NAME` resolves in the row's own file scope; an unresolved name, a real literal or out-of-grammar syntax is an error. Grammar, semantics, persistence and emission are specified in `specs/spec-eval-expressions.md`.
- **Persists**: The evaluated integer in the named field and, where the section's schema declares it (`constants`, not enum entries), the qualified canonical expression in `evalCanonical`, which `pysrc/emissionUtils.py::emitExpr` translates per target language.

### Special Types

#### `param`
- **Purpose**: Instance-specific parameter (not constant)
- **Behavior**: Checks if value is a block parameter, otherwise treats as const
- **Use Case**: Values that vary per block instance

#### `subkey`
- **Purpose**: Like `required` but used in specific nested contexts
- **Behavior**: Must be present, no special processing

#### `outer`
- **Purpose**: Reference an outer field (not just key field)
- **Use Case**: When nested table needs parent's data field, not just key

#### `outerkeyKey`
- **Purpose**: Copy the parent's `{field}Key` qualified key field
- **Distinguishes**: Gets the contextualized key, not just the value

#### `combo`
- **Purpose**: Field created by concatenating other fields
- **Defined**: Via `_combo` directive in schema
- **Behavior**: Processed after constituent fields are populated
- **Unstated source**: a `combo` field whose source is an unstated optional field, whether the yaml omits it or writes it as `~`, is itself unstated, so the parser sets it to the empty string and skips its validator, the same way it skips an unstated optional field. This is how a block-local reference such as `blocksresets.blockClock` (block + clock, validated against `blocksclocks.blockclock`) is checked only when the author names a clock; an unstated `clock:` means the block default and names nothing to look up. Key combos (`_key`) are exempt, since an empty component is part of the row's identity, as with a connection's optional `name`/`srcport`.
- **Block-local reference**: a combo FK is how a row references a block's sub-table by pairing the block with the name; the parent key (`block`) is one component and the referenced name the other, so the match is confined to that block without a scope keyword. `parameters.variants.params.blockParam` against `blocksparams`, the block clock/reset references above, and `memories.blockClock` (a top-level row, not nested under the block, referencing the block's `clocks:` sub-table) are the examples.

#### `dataGroup`
- **Purpose**: Creates a nested table with at most one row per parent, sharing the parent's primary key
- **Behavior**: 
  - Table-level attribute (specified in `_attribs` array)
  - No explicit `key` field needed - automatically inherits parent's storage key
  - Creates separate database table but logically extends parent record
  - Each parent entry has at most one dataGroup entry. A parent that omits the group has no row in its table, and `projectOpen` loads the field as `None`. Add `required` to the group's `_attribs` to reject the omission at parse time. Leave it out where the group is optional by design (`blocks.addressBlock`, `interface_defs.backpressure`). `interface_defs.sc_channel` is not marked required either
- **Use Case**: Organizing related fields into logical groups without creating multi-entry nested tables
- **Example**: `sc_channel` under `interface_defs` - groups SystemC channel-specific fields; `backpressure` under `interface_defs` is a group present only on elastic definitions
- **Schema Pattern**:
```yaml
interface_defs:
  interface_type: key
  sc_channel:
    _attribs: [dataGroup]    # No 'multiple', no explicit key field
    type: required           # sc_channel fields...
    param_cast: optional
```
- **Database Result**: `interface_defssc_channel` table with `interface_typeKey` as storage key (inherited from parent)

#### `post`
- **Purpose**: Trigger post-processing function after field processing
- **Defined**: Via `_post` directive mapping section to function name

#### `auto`
- **Purpose**: Custom processing via dedicated function
- **Pattern**: Function name from schema's `fnStr` mapping
- **Return**: Can return single value or dict of multiple fields

## Attributes

Attributes modify how tables and fields are processed. Specified in `_attribs` array.

### Table-Level Attributes

#### `multiple`
- **Meaning**: Table can have multiple entries (typical case)
- **Database**: Creates table with multiple rows
- **Absence**: If not specified, only single entry expected

#### `flat`
- **Meaning**: Maintain an additional top-level index of this section keyed by each row's qualified storage key (`flatData[section][qualifiedStorageKey]`), in parallel with the per-context-bucket storage (`data[section][context][name]`). Sets `Node.is_flat` in `schema.py`.
- **Dedup consequence**: `addFlatRecord` enforces one row per qualified storage key **for flat sections only**. Non-flat sections are stored per-context bucket and are NOT deduplicated across files — two mutually-invisible files may legitimately hold same-named rows. (Example: `parametersvariantsparams` is non-flat, so its leaf binding rows are bucketed per context and are not cross-file deduplicated.)
- **Foreign-key consequence**: A plain (non-combo) `_validate: section:` foreign key may target ONLY a flat section, and its `field:` must name that section's storage key. This is enforced at schema-validation time (`schema.py::_validate_foreign_key_lookups`). See "Foreign-Key Invariants" under `_validate`.
- **Orthogonality**: `flat` describes an index/dedup policy; it is independent of `collapsed`/`multiple`/`dataGroup`, which describe nesting shape. A section may be both `flat` and `multiple`, or `flat` and `collapsed`.

#### `projectScope`
- **Meaning**: The section is authored in the **project file**, not in design YAML, and its rows are stored in a bucket keyed by the declaring `projectName` (`data[section][projectName][name]`) rather than by a YAML file context. Sets `Node.is_project_scope` in `schema.py`.
- **Parsing**: A pre-pass in `projectCreate` (`processProjectScopeSections`) parses these sections from every project file in the build — the root project file and each child project file reached through `projectFiles:` — before the main YAML loop runs. The pre-pass is required because the root project file is never handed to the ordinary parser at all, and because `projectFiles:` entries create no include-dependency edge, so no design file is ordered after its project file. The RAW project file content is used, bypassing the base/pro/user merge: a declaration shipped in `$a2c/config/project.yaml` must not silently appear in every project.
- **Parse order within a project file is schema declaration order**, not the order the author wrote the sections in. Foreign keys are validated at parse time, so a project-scoped section referencing another (`resets.clock` → `clocks`) must be parsed after it; the authored key order must not decide whether a valid project file is accepted. Declare a project-scoped section in `config/schema.yaml` *after* any project-scoped section it references — **enforced** at schema-validation time (Foreign-Key Invariants rule 9), because otherwise reordering two sections in this file silently breaks every valid project file in every project.
- **Also a top-level section only**: `projectScope` on a nested node is rejected. The pre-pass selects the sections to parse by top-level section name, so the attribute is inert on a sub-node — it would neither be parsed from the project file nor bring its own foreign keys under the bucket-context rule below. Enforced in `schema.py::_validate_project_scope_sections`.
- **One bucket per `projectName`**: no two project files in one build may declare the same `projectName`, whether or not either of them authors a project-scoped section, and a `projectName` may not equal a YAML context key. Both would put two projects' declarations in one `data[section][projectName]` bucket, so each project's references would resolve against the other's declarations, and `projectFileByName` would name the wrong file in the diagnostics. Both are rejected for every project file the build reaches: a project owns a bucket whether it declares a project-scoped section or receives an injected one (see **Built-in declarations** below).
- **Not a context**: the bucket is registered in no context registry — not `yamlContext`, `includeValid`, `includeName`, the persisted `YAMLCONTEXT` blob, or `CONTEXTNODEDIR` — so no generated context header is emitted for a project file and no context-iterating consumer sees a key that is not a design YAML file. The single exception is the identity entry `contextOwningProject[projectName] = projectName`.
- **Reading the rows**: the `projectName` bucket is the *parse-time* shape (`projectCreate.data[section][projectName][name]`, plus the `flat` index under `flatData[section]['<name>/<projectName>']`). After `projectOpen` the normal loading contract applies — `data[section]` is keyed by qualified storage key — and a row's declaring project is its `_context` field. A `projectOpen` view selects a project's rows by `_context`; it must not try to resolve a project name through the context helpers, which do not know it.
- **Config**: project-scoped section names join the `notConfig` set, so they are not also persisted into the DB-backed config, and they join `ignoreSections`, so a child project file walked as ordinary YAML does not parse them a second time into that file's context.
- **Reference**: only via `_validate: scope: project` (see `_validate`). A project-scoped section must **always** be `flat` — not only when it is a foreign-key target — because a composed build tells two projects' rows apart by the qualified storage key (`<name>/<projectName>`) that only the flat index maintains. Enforced in `schema.py::_validate_project_scope_sections`.
- **A field OF a project-scoped section may not use the include chain.** Such a row is parsed with the declaring `projectName` as its context, which is a bucket key and not a `yamlContext` key, so an include-chain walk has nothing to walk. A `section:` validator on such a field must declare `scope: project` (or `scope: global`, with the signoff that always requires). This covers the section's own fields, the fields of every sub-table, and the fields of its `_dataSchema` and that node's own subtree — all are parsed with the bucket as context. Enforced in `schema.py::_validate_foreign_key_lookups`.
- **One-way door**: a section name used in the project file cannot also be a design-YAML section. This is **enforced**, not structural: `ignoreSections` is consulted before the unknown-section check, so a project-scoped section authored in a design YAML would otherwise be dropped with no diagnostic at all. `processSingleFile` rejects it, exempting the child project file contexts that legitimately carry it. The reverse direction — a design section authored in a project file — is **not** enforced, because project files legitimately carry many non-schema keys.
- **Built-in declarations**: a section named in `projectCreate.IMPLICIT_PROJECT_DECLARATIONS` is parsed from a built-in body for any project whose project file does not author it, through the same pre-pass and the same validation. Injection is per section and all-or-nothing: a project authoring the section owns it completely and receives no built-in row, which is what keeps a per-project rule such as exactly-one-default trivially true. An injected section is a reason to create the project's bucket, so under the shipped schema every project owns one. Injected rows carry no source line, so a diagnostic naming one reports the project file alone.
- **Example**: `clocks:` / `resets:` in `config/schema.yaml`.

#### `optional`
- **Meaning**: Entire table/field may be omitted
- **Validation**: No error if missing

#### `required`
- **Meaning**: Table/field must be present
- **Validation**: Error if missing

#### `collapsed`
- **Critical**: YAML structure doesn't create a new nesting level
- **Behavior**: 
  - Parser doesn't look for field name as a key in YAML
  - Instead, processes parent's data directly
  - Nested items' anchors become part of composite keys
- **Use Case**: When YAML readability requires inline data but logical structure is nested
- **Example**:
```yaml
# Schema with collapsed
modportGroups:
  _attribs: [collapsed, multiple]
  modportGroup: anchor

# YAML (no "modportGroups:" key needed)
modports:
  src:
    inputs: [...]   # "inputs" becomes modportGroup anchor
    outputs: [...]  # "outputs" becomes modportGroup anchor
```

#### `singleEntryList`
- **Purpose**: YAML list where each item becomes a table entry
- **Key Field**: Must define `listkey` field to capture list value
- **Example**:
```yaml
# Schema
mappedFrom:
  _attribs: [singleEntryList, multiple]
  mapped_type: listkey

# YAML
mappedFrom: ['reg_ro', 'reg_rw']

# Database
{mapped_type: 'reg_ro', interface_type: 'status'}
{mapped_type: 'reg_rw', interface_type: 'status'}
```

#### `dataGroup`
- **Critical**: Creates a nested table with at most one row per parent, sharing the parent's primary key
- **Behavior**:
  - Unlike `multiple` tables, at most one dataGroup entry per parent; an omitted group loads as `None`
  - No explicit `key` field specification in schema - automatically inherits parent's key
  - Creates separate database table for organizational purposes
  - Used to group related fields without creating multi-entry nested structure
- **Schema Requirements**:
  - Must be a nested table (not top-level)
  - Do NOT specify a `key` field - schema validation will configure key inheritance
  - Do NOT include `multiple` attribute - a parent can have at most one row
- **Example**:
```yaml
interface_defs:
  interface_type: key
  sc_channel:
    _attribs: [dataGroup]
    type: required
    param_cast: optional
```
- **Result**: `interface_defssc_channel` table where each entry's storage key matches its parent's `interface_typeKey`

## Directives

Special keys that define schema metadata (prefixed with underscore).

### `_attribs`
- **Purpose**: Array of attributes for this table/field
- **Example**: `_attribs: [required, multiple, collapsed]`

### `_key`
- **Purpose**: Define composite key from multiple fields
- **Behavior**: 
  - Lists fields that form the composite key
  - Each field type (outerkey, anchor, required, etc.) determines source
  - Composite key constructed by concatenating field values
- **Example**:
```yaml
modportGroupId:
  _key:
    modport: outerkey      # From parent
    modportGroup: anchor   # From YAML structure
# Result: "srcinputs"; generated qualified field is modportGroupIdKey
```

### `_combo`
- **Purpose**: Define field as concatenation of other fields
- **Format**: Maps field name to array of constituent fields
- **Example**:
```yaml
_combo:
  fullName: [firstName, lastName]
```

### `_validate`
- **Purpose**: Validation rules for field values
- **Types**:
  - `values`: Array of allowed values
  - `section`: Reference to another table for validation
  - `scope`: Context for validation lookup
- **Example**:
```yaml
blockType:
  _validate:
    section: blocks
    field: block
```

Omit `scope` for the referring row's include-chain scope. Global lookup discards
include-chain isolation and is therefore undesired. Adding or retaining
`scope: global` requires explicit architect signoff.

`scope: project` resolves against the referring row's **owning project** instead
of its include chain. It is the only way to reach a `projectScope` section, and
it may target nothing else — both directions are enforced at schema-validation
time. Resolution is a direct hit in the owning project's bucket
(`data[section][contextOwningProject[referringContext]][name]`), not a walk:
there is no include-chain search and no `_a2csystem` fallback, so a reference
resolves in its own project or not at all. That is what lets two composed
projects declare the same name as two separate, unambiguous rows, which
`scope: global` cannot do (`_lookupInGlobal` reports duplicates as an error).

Because resolution is owner-relative, `scope: project` cannot be placed on a
field of a section that the shipped **system files** author: those rows are parsed
into the `_a2csystem` special context, which belongs to no project and therefore
has no bucket to hit. Such a reference is reported as an error at parse time.

The set of valid `scope` values is therefore: omitted (include chain),
`project`, and `global`. Any other value is a schema error, on every validator —
including a `values:` validator, where `scope` has no meaning at all.

#### Foreign-Key Invariants (enforced in `schema.py::_validate_foreign_key_lookups`)

These are checked at schema-validation time; a violation is a schema bug that fails fast. They also define exactly what `processYaml.py::validateForeignKey` may assume at parse time:

1. A `_validate: section:` must name an existing section.
2. Its `field:` must name an existing field in that section.
3. **Plain (non-combo) FK**: the target section must be `flat`, and `field:` must name the target's storage key. Resolution is a scoped `lookupInScope` walking the referring row's include chain (plus the `_a2csystem` fallback).
4. **Combo FK**: the target field must also be a combo, and the source and target combo sources must be identical. Resolution walks target rows in scope order and matches the component fields.
5. `scope:`, when present, must be `project` or `global`. Checked on **every** validator, not only `section:` ones. An unrecognized value would otherwise reach `lookupInScope` as a context name and fail there on a missing key, far from the schema line that caused it.
6. `scope: project` and a `projectScope` target imply each other, in both directions. A project-scoped section lives in a `projectName`-keyed bucket rather than a file context, so an include-chain or global lookup could never find it.
7. A `section:` validator on a field **of** a `projectScope` section must declare a `scope:`. Its row is parsed with the declaring `projectName` as context, so the include-chain default would index `yamlContext` with a key that does not exist. The rule applies to the section's own fields and to every node in its subtree, which for this purpose means its sub-tables **and** its `_dataSchema` node with that node's own subtree: `_dataSchema` is the parse-time shape of the same rows and is deliberately absent from `Node.sub_nodes`, so it has to be followed explicitly (`Schema._project_scope_node_paths`).
8. **A combo FK may not declare `scope: project`.** Project resolution is a direct dict hit on the target's storage key; it never walks target rows comparing combo component fields, so a combo FK declaring it would silently skip component matching.
9. **A `scope: project` target must be declared earlier in this file than the `projectScope` section that references it.** The project-file pre-pass parses project-scoped sections in schema declaration order and resolves foreign keys as it parses, so a target declared later is not yet in its bucket and an entirely valid project file is rejected. Without this rule, swapping two sections in `config/schema.yaml` breaks every project file in every project with nothing pointing at the cause. A section referencing itself is allowed: its rows resolve in authored order within the section.

### `_post`
- **Purpose**: Name a post-processing function invoked after a row of this section is fully processed.
- **Firing contract** (see the tail dispatch in `processYaml.py::processSimple`):
  - Fires at the **tail of `processSimple`**, AFTER all of the row's fields — including recursively processed nested/collapsed children — are populated. Child data and combo/`{field}Key` fields are therefore already available to the hook.
  - Fires **once per row** of the section it is attached to. A hook on a collapsed leaf (e.g. `parametersvariantsparams`) fires per leaf binding row, not once per parent.
  - Runs in the **row's own file scope**: the hook receives that row's `yamlFile` and must resolve references with `lookupInScope(objType, yamlFile, name)`. Do not iterate other context buckets from inside a `_post` hook — that breaks the scope model (see Governing Invariants and "Choosing Where a Validation Belongs").
- **Not a project-wide pass.** For an inherently aggregate cross-file check, use a pass in `projectCreate` after `processYamls()`, not a `_post` hook. See `_post_validateBlockParamBacking` and `_post_validateVariantBindingSizing` for correct row-level, scope-respecting hooks.
- **Example**: `_post: _post_process_blocks`

### `_singular`
- **Purpose**: Handle single-value shorthand in YAML
- **Example**: If YAML has `parameter: width` instead of `parameter: {name: width}`
- **Maps**: Single value to specified field name
- **Scope**: Applies only to sections that declare `_singular`. A scalar authored for a non-`_singular` section is not coerced and is malformed YAML.

### `_mapto`
- **Purpose**: Rename field in database (maps YAML field to different DB column)
- **Use Case**: When DB schema differs from YAML structure

## Choosing Where a Validation Belongs

Decide in this order; stop at the first that fits. See "Governing Invariants" for the scope and parse-ordering properties these choices depend on.

- **Enum / fixed value set** → schema `_validate: values:`. No scope; a pure per-field check.
- **Reference into another section that this row names directly** → schema `_validate: section:/field:`.
  - Scope: omit `scope` for the referring row's include chain. `scope: yamlFile` is not a special value. `scope: global` is undesired and requires explicit architect signoff because it discards include-chain isolation.
  - Requires the target to be `flat` (plain FK) or combo-matched (combo FK) — see Foreign-Key Invariants.
  - Parse-time guarantee: when validation succeeds, the matched target row was already parsed and is in scope. The FK does not reorder sections or rows, and it says nothing about unmatched rows in the target section.
- **One row, cross-checked against something a plain FK cannot express** (e.g. a context-scoped section like `constants`, a derived value, or a "this row must bind all of a related section's rows" completeness check) → a `_post` hook on that section.
  - Runs per row, in the row's own file scope, after children are populated. Resolve references with `lookupInScope(objType, yamlFile, name)`.
  - Every referenced row must be guaranteed to have been processed already, normally by an FK on this row or by an earlier included file/section. Otherwise use a post-`processYamls()` pass.
  - Examples: `_post_validateBlockParamBacking`, `_post_validateVariantBindingSizing`, and `_post_validateVariantParameterCompleteness` — the last is the canonical case of a per-row `_post` that resolves a foreign reference in the row's own scope: it resolves each variant row's block via `lookupInScope('blocks', yamlFile, block)`, then compares the block's declared params against the row's bound params, with no global bucket iteration.
- **Inherently aggregate, with no single row to hook, or dependent on rows whose parse order cannot be guaranteed** → a project-wide pass in `projectCreate`, after `processYamls()`.
  - Prefer an FK plus a row hook when the source row directly names a target. Use the project-wide pass when the failing condition produces no row to attach to, or when all relevant rows must exist before the check can be evaluated.
  - The real example is `validateBlockParamScopeUniqueness`: for every `blocksparams` row it walks the block's own include chain and counts every file declaring the param's name as an ipParameters constant. A `blocks:` section authored above the referring file's own `ipParameters:` section leaves that section unparsed at the point a per-row hook on the block would fire, so the count can only be taken once every file in the project has parsed.
  - When such a pass does resolve references, resolve each in its own scope via `lookupInScope`. Do NOT iterate every context bucket and treat co-existence of same-named rows as a conflict — that ignores include-chain visibility and produces false positives across mutually-invisible scopes. A completeness check like "a variant binds all its block's params" resolves by scope and therefore belongs in a per-row `_post` (`_post_validateVariantParameterCompleteness`), not here.

## Common Patterns

### Pattern 1: Simple Top-Level Table

```yaml
# illustrative section; see schema.yaml for real field lists
settings:
  _attribs: [multiple]
  setting: key
  value: required
  description: optional
```

### Pattern 2: Nested Table with Parent Reference

```yaml
blocks:
  block: key
  params:
    _attribs: [optional, multiple]
    block: outerkey        # References parent block
    param: key
    value: required
```

**Database**: `blocksparams` table with `block` as foreign key

### Pattern 3: Single Entry List

```yaml
interface_defs:
  interface_type: key
  parameters:
    _attribs: [optional, singleEntryList, multiple]
    interface_type: outerkey
    parameter: listkey
```

**YAML**:
```yaml
interface_defs:
  axi_read:
    parameters: [addr_t, data_t]
```

**Database**: Two rows in `interface_defsparameters`:
- `{interface_type: 'axi_read', parameter: 'addr_t'}`
- `{interface_type: 'axi_read', parameter: 'data_t'}`

### Pattern 4: Collapsed Nested Table with Anchor

```yaml
modports:
  _attribs: [required, multiple]
  interface_type: outerkey
  modport: key
  modportGroups:
    _attribs: [optional, multiple, collapsed]
    modportGroup: key       # Nested key captures the YAML anchor;
                            # parent fields and storage key are automatic
```

**YAML**:
```yaml
modports:
  src:
    inputs: [a, b]    # "inputs" is anchor for modportGroup
    outputs: [c]      # "outputs" is anchor for modportGroup
```

**Database** (`interface_defsmodportsmodportGroups`):
- `{interface_type: 'status', modport: 'src', modportGroup: 'inputs', interface_typemodportmodportGroup: 'statussrcinputs', interface_typemodportmodportGroupKey: 'statussrcinputs/_a2csystem'}`
- `{interface_type: 'status', modport: 'src', modportGroup: 'outputs', interface_typemodportmodportGroup: 'statussrcoutputs', interface_typemodportmodportGroupKey: 'statussrcoutputs/_a2csystem'}`

### Pattern 5: Composite Key without Anchor

```yaml
connections:
  connection: key
  ends:
    _attribs: [multiple]
    connection: outerkey
    direction: required
    endKey:
      _key:
        connection: outerkey
        direction: required
```

**Database**: Key is the direct concatenation `{connection}{direction}` (e.g.,
`conn1src`, `conn1dst`); its qualified key appends `/context`.

### Pattern 6: Context-Aware Validation

```yaml
blocks:
  block: key
  parentBlock: optional
  parentBlockKey:
    _validate:
      section: blocks
      field: block
```

**Behavior**: With `scope` omitted, validates that `parentBlock` exists in the
referring row's include-chain scope. The referenced block must already have
been processed.

### Pattern 7: DataGroup Table (at most one row per parent)

```yaml
interface_defs:
  interface_type: key
  # ... other fields ...
  sc_channel:
    _attribs: [dataGroup]     # Note: No 'multiple', no explicit key field
    type: required
    param_cast: optional
    multicycle_types:
      _attribs: [optional, singleEntryList, multiple]
      multicycle_type: listkey
```

**Key Characteristics**:
- No explicit `key` field in `sc_channel` - automatically inherits parent's key
- `_attribs: [dataGroup]` allows at most one row per parent
- Cannot have multiple `sc_channel` entries per `interface_defs` entry
- Creates separate table `interface_defssc_channel` for organizational purposes

**Database Result**:
```python
# interface_defs table
{interface_type: 'apb', interface_typeKey: 'apb/_a2csystem', ...}

# interface_defssc_channel table (inherits key)
{interface_typeKey: 'apb/_a2csystem', type: 'sc_fifo', param_cast: 'data_t', ...}
```

**In-Memory Access** (after loading):
```python
prj.data['interface_defs']['apb/_a2csystem']['sc_channel'] = {
    'type': 'sc_fifo',
    'param_cast': 'data_t',
    'multicycle_types': {...}
}
```

**Use Case**: When you need to organize related fields into a logical group but don't want the complexity of multi-entry nested tables. Common for optional field groups or fields specific to certain subtypes.

## Schema Extensions

A project or Pro adds sections and fields to the schema by listing fragment files under `schemaExtensions:` in `project.yaml`.

```yaml
schemaExtensions:
  - $a2c/config/fwQueueSchema.yaml   # a builder fragment
  - $root/schema/projectExtras.yaml  # a dirs: macro
  - schema/moreExtras.yaml           # relative to the root project file
```

**Merge order.** `mergeProjectConfig()` appends the lists in base, Pro, user order (`list_append` in `MERGE_SPEC`). `Schema()` merges the fragments in that order, so a fragment may extend a section an earlier fragment added.

**Paths.** An entry resolves the way a `postProcess:` script path does. `expandDirMacros()` expands a leading `$a2c` or a macro from the root project's `dirs:`, and `basePathRelative()` joins the result to the root project file's directory, which leaves an absolute path unchanged. A missing file stops the build. Base and Pro entries therefore start with `$a2c/`. A file listed more than once across the base, Pro and user lists stops the build with an error naming the layers that list it. So does a fragment whose top level is not a mapping, an empty file included. A root `schemaExtensions:` key that is not a list stops the build, naming the root project file.

**Child projects.** Only the root project's list applies, after the base and Pro lists. A child project file may carry `schemaExtensions:` for its own standalone build, but a root that opens it ignores that list, so the root lists every fragment its build needs.

**Fragment format.** A fragment has the format of `config/schema.yaml`. It may add a new top-level section, written as it would be in the schema file. It may add a field or a sub-table to an existing section or sub-table, by restating the path down to the new key:

```yaml
blocks:                 # existing section, restated as a path only
  fwQueues:             # new sub-table
    _attribs: [optional, multiple]
    queue: key
    depth: required
```

**Add-only rule.** A fragment may restate an existing section or sub-table only to reach a new key beneath it. Restating any other existing key, such as a field or a field's `_type` or `_validate`, is a redefinition. Every `_`-prefixed directive (`_attribs`, `_key`, `_singular`, `_mapto` and the rest) under an existing node counts as a redefinition, even where the node does not set it, because it changes how existing rows parse. A `_mapto` alias such as `enums` cannot be extended, so extend the section it names. A key added by an earlier fragment counts as existing. `Schema()` reports a redefinition with the fragment's file and line, the file that defined the key, and the full key path, then stops.

**Declaration order.** A new key goes after the existing keys of the node it extends. The schema file's order is kept, and an added field is processed after the existing fields of its row.

**Validation.** `Schema()` validates the merged schema in one pass, as if it were one file, so a fragment field may reference base sections and fields. A schema error inside a fragment names the fragment file, with a line number where the schema error already reports one. A `post(...)` or `auto(...)` type in a fragment names a `projectCreate` method, as in the schema file, so a fragment can only use functions that already exist there. `projectOpen` loads the saved merged schema, so a fragment table loads like any other table. Its rows are in `prj.data`, and nested rows attach to their parent row.

**`dbSchema`.** Fragments merge onto whichever schema file `dbSchema:` names.

**Derived rows.** A fragment adds no processing step. A feature that derives rows from a fragment table does it in a script listed under `postProcess:`.

**Rebuild tracking.** The build manifest lists every fragment in `A2C_YAML_FILES`, so editing one rebuilds the db.

## Processing Flow

### 1. Schema Validation (`schema.py`)
- Parse schema.yaml
- Merge the `schemaExtensions:` fragments onto it (see Schema Extensions)
- Validate field types are in `valid_field_types`
- Build node/field hierarchy
- Check for reserved key usage
- Validate `_key` and `_combo` references

### 2. YAML Processing (`processYaml.py`)

#### For Each YAML File:
1. **Load YAML** with line number tracking (lc)
2. **Identify Section** (blocks, interfaces, etc.)
3. **For Each Entry**:
   - Call `processSimple(section, anchor, item, yamlFile, ...)`
   - `anchor` = YAML key for this entry
   - `item` = YAML value (dict or scalar)

#### Custom Sections:
Some YAML root sections are handled before schema lookup because they need custom dispatch instead of their own table schema.

- `connections`: custom connection expansion and endpoint handling.
- `ipParameters`: IP-local parameterization container. Its child sections (`constants`, `types`, and `_mapto` aliases such as `enums`) are processed through their normal schemas, then marked parameterizable by the section handlers.

Custom sections may not have a top-level schema entry. When adding one, register it in `processYaml.py` and document whether it delegates to existing schemas or owns all processing itself.

#### `processSimple` Flow:
1. **Schema Lookup**: Get field definitions for this section
2. **Singular Conversion**: If single value, wrap in dict
3. **Field Validation**: Check for unknown fields (warn if not in schema)
4. **Field Processing**: For each field in schema:
   - **Dict Type** → Nested table → Call `processSubTable`
   - **Key Type** → Handle composite keys, assign anchor
   - **Anchor Type** → Store YAML anchor directly
   - **Required/Optional** → Get from item or use default
   - **Const** → Parse numeric/constant reference
   - **Outer Types** → Copy from parent entry
   - **Auto** → Call custom handler function
5. **Validation**: Check values against `_validate` rules
6. **Post-Processing**: Call `_post` function if defined
7. **Return**: Processed entry dict

**`item` shapes and the `outer` distinction**: At the top-level dispatch (`outer == None`), `item` is a mapping of fields, and a non-mapping there is malformed YAML. In nested processing (`outer != None`), `item` may instead be a scalar — coerced to a mapping for a `_singular` section — or a list, which a collapsed child table (for example a `singleEntryList` group) consumes directly rather than iterating as fields. Only the `outer == None` field walk requires a mapping.

#### `processSubTable` Flow:
1. **Schema Lookup**: Get nested schema definition
2. **Attribute Check**: Check for `collapsed`, `singleEntryList`, `multiple`
3. **Key Construction**:
   - Normal: Use YAML anchor as-is
   - Nested/collapsed storage: Concatenate parent storage key and anchor with no separator (`parentanchor`)
4. **Iterate Items**: Call `processSimple` for each nested entry
5. **Store**: Add to both local return and global `self.data`

### 3. Database Creation (`projectCreate`)
- Iterate through `self.data` structure
- Create tables from section names
- Insert rows with all fields (including qualified keys)
- Nested tables automatically linked via `outerkey` fields

### Data Contract by Phase

Do not interchange these shapes; they belong to different phases:

1. **Parse-time `projectCreate.data`** stores every schema section in context
   buckets: `data[section][yamlFile][storageKey]`.
2. **Parse-time `projectCreate.flatData`** exists only for sections marked
   `flat` and indexes the same row objects by qualified storage key:
   `flatData[section][qualifiedStorageKey]`. The `flat` attribute describes
   this parse-time index; it does not describe SQL table layout.
3. **SQLite** stores every schema node as a relational table. Nested table names
   concatenate their schema path, such as `parametersvariantsparams`.
4. **Loaded `projectOpen.data`** indexes each table's rows by qualified storage
   key. It also attaches nested children beneath their parent rows to reconstruct
   the authored hierarchy.
5. **Loaded `projectOpen.data_by_parent`** is the secondary index for nested
   tables: `data_by_parent[table][qualifiedParentStorageKey][nestedIndex]`.

Code running during parsing must use the first two contracts. Generator-facing
code running after `projectOpen` must use the last two and should normally use
the reconstructed parent hierarchy.

### 4. Database Loading (`projectOpen`)

Database loading happens in depth-first order (children before parents) to enable efficient nested structure assembly.

#### Critical Distinction: SQL vs In-Memory Access

**Database Table Names** (flat, for SQL queries):
- Nested tables have concatenated names: `parametersvariants`, `interface_defsmodports`, `connectionsends`
- Used in SQL queries: `SELECT * FROM parametersvariants WHERE block = ?`
- Example from `postParseChecks.py`:
```python
sql = "select variant from parametersvariants where block = instances.instanceType"
```

**In-Memory Data Access** (hierarchical, after loading):
- Nested tables are reconstructed under their parent in the dict structure
- Access via parent key, then nested field name
- Example: `self.data['parameters'][qualBlock]['variants']` (NOT `self.data['parametersvariants'][qualBlock]`)
- Example from `processYaml.py`:
```python
def getQualBlockVariants(self, qualBlock):
    variants = []
    variantData = self.data['parameters'].get(qualBlock, {}).get('variants', {})
    for _, data in variantData.items():
        if data['variant'] not in variants:
            variants.append(data['variant'])
    return variants
```

This dual nature exists because:
- **Database**: Flat relational tables for efficient queries
- **In-Memory**: Hierarchical structure matching YAML for code convenience

#### Two-Index System

The loading system maintains two data structures:

1. **`self.data[tableName]`**: Primary index by each table's own storage key
   - Used for top-level table lookups
   - Format: `{storage_key: entry_dict}`
   - Example: `self.data['interface_defs']['apb/_a2csystem'] = {...}`
   - For multi-entry tables: Also stores individual entries by their qualified storage keys
   - Example: `self.data['parametersvariantsparams']['blockFv1widthmixed/mixed.yaml'] = {...}`

2. **`self.data_by_parent[tableName]`**: Secondary index by parent's storage key (nested tables only)
   - Used for efficient child lookups when loading parent tables
   - Format: `{parent_storage_key: {unqualified_anchor: entry_dict}}`
   - Children indexed by unqualified anchor (just the anchor, e.g., `'inputs'`) for easier access
   - Example: `self.data_by_parent['interface_defsmodportsmodportGroups']['apbsrc/_a2csystem'] = {'inputs': {...}, 'outputs': {...}}`
   - For multi-entry tables: Both indexes maintained simultaneously during loading

#### Multi-Entry Table Dual Storage

Multi-entry nested tables (marked with `multiple` attribute) maintain **two simultaneous storage locations** during loading:

**1. Table-Level Storage** (`self.data[tableName]`):
- Each individual entry stored with its own qualified storage key
- Enables direct table-wide lookups and queries
- Example for the `parametersvariantsparams` leaf table:
```python
self.data['parametersvariantsparams'] = {
    'blockFv1widthmixed/mixed.yaml': {'block': 'blockF', 'variant': 'v1', 'param': 'width', ...},
    'blockFv1heightmixed/mixed.yaml': {'block': 'blockF', 'variant': 'v1', 'param': 'height', ...},
    'blockFv2widthmixed/mixed.yaml': {'block': 'blockF', 'variant': 'v2', 'param': 'width', ...},
    ...
}
```

**2. Grouped Parent-Indexed Storage** (`self.data_by_parent[tableName]`):
- Entries grouped by parent's storage key, indexed by anchor within each group
- Enables efficient nested structure reconstruction
- The outer key is the qualified storage key of the immediate parent row; the
  inner key is selected from the child node's anchor or storage-key metadata.
```python
self.data_by_parent['parametersvariantsparams'] = {
    qualified_variant_key: {
        'width': {'block': 'blockF', 'variant': 'v1', 'param': 'width', ...},
        'height': {'block': 'blockF', 'variant': 'v1', 'param': 'height', ...},
        ...
    }
}
```

**Why Both?**
- Flat storage: For table-wide operations, SQL-like access patterns
- Grouped storage: For reconstructing hierarchical in-memory structure that matches YAML
- Both populated simultaneously during `loadTable()` for efficiency

#### Parameter Variant Identity

Variants are authored as a nested mapping (`<block>: { <variant>: { <param>: <value> } }`),
so the `parameters` section is a 3-level nesting: `parameters` → `variants`
(the intermediate `(block, variant)` table) → `params` (the leaf binding rows).
The leaf table is therefore `parametersvariantsparams`; the individual binding
rows and their identity fields live there. `parametersvariants` holds only the
`(block, variant)` intermediate rows.

- `parametersvariantsparams.param` is the bare user-authored parameter name and remains the emitted HDL/SystemC Config field name.
- `parametersvariantsparams.blockParamKey` is the block-scoped target parameter identity. It validates the schema-built `blockParam` combo against `blocksparams.blockparam` and should be used for foreign-key joins, override maps, and other identity-sensitive comparisons.
- `parametersvariantsparams.blockVariantParamKey` is the unique row key for one `(block, variant, param)` variant binding row (the combo also carries the declaring `projectName`).
- Bare `parametersvariantsparams.param` is not sufficient as a foreign-key identity when multiple visible blocks declare the same parameter name, for example two blocks that both declare `WIDTH`.

Example:
```python
self.data['parametersvariantsparams']['blockFv1widthmixed/mixed.yaml'] = {
    'param': 'width',
    'blockParamKey': 'blockFwidth/mixed.yaml',
    'blockVariantParamKey': 'blockFv1widthmixed/mixed.yaml',
    ...
}
# In-memory hierarchical access (leaf under variant under block):
self.data['parameters'][qualBlock]['variants'][variant]['params'][param]
```

Template emission should continue to use `param` for generated field names; only identity-sensitive logic should use `blockParamKey`.

**The nested access path above drops the declaring project.** A variant is
identified by `(block, variant, declaring project)`, and two projects composing
one reusable IP may legitimately bind one label at different values. The nested
dict has one slot per `(block, variant, param)`, so it holds whichever binding
was parsed last and silently discards the other. Read a value through it and a
build can emit one number in its SystemC Config and another in its Verilated SV
top. Iterate `parametersvariantsparams` instead, or take the value from the
descriptor `calcVariantConfigDescriptors` persists per declaring project. An
instance's variant resolves through the include scope of its own file;
`INSTANCEVARIANTDECLARERS` records the declaring project that resolution
picked, per instance. See `GENERATOR_ARCHITECTURE.md`, "Project-qualified
parameter bindings".

#### Loading Process

1. **Load Subtables First**: Depth-first traversal ensures all children loaded before parents
2. **Build Both Indexes**: For multi-entry nested tables, populate both `data` and `data_by_parent` simultaneously
3. **Attach Children**: When loading parent table, lookup children using `data_by_parent[childTable][parent_storage_key]`
4. **Key Strategy**: 
   - Top-level storage: Always uses qualified keys (storage_key_field_qualified)
   - Nested dict reconstruction: Uses anchor field for user-friendly structure
   - DataGroup tables: Share parent's storage key (at most one row per parent)

#### Example: Loading interface_defs → modports → modportGroups

```python
# Step 1: Load interface_defsmodportsmodportGroups (deepest first)
# Creates:
self.data['interface_defsmodportsmodportGroups']['apbsrcinputs/_a2csystem'] = {
    'modportGroup': 'inputs',
    'interface_typemodportKey': 'apbsrc/_a2csystem',
    ...
}

# Also creates:
self.data_by_parent['interface_defsmodportsmodportGroups']['apbsrc/_a2csystem'] = {
    'inputs': {...},   # Indexed by unqualified anchor (easier access)
    'outputs': {...}
}

# Step 2: Load modports (parents of modportGroups)
# When processing a modport row, looks up its children:
parent_storage_key = 'apbsrc/_a2csystem'  # From interface_typemodportKey
children = self.data_by_parent['interface_defsmodportsmodportGroups'][parent_storage_key]
modport_row['modportGroups'] = children  # Attach with anchor-based keys

# Step 3: Load interface_defs (top level)
# Similar process for attaching modports to interface_defs
```

## Node API Reference

The `Node` class (in `schema.py`) provides methods for automated key building:

### Key Attributes

#### `storage_key_field: Optional[str]`
The unqualified field name used as the primary key for this table's database storage.
- For simple keys: Same as the key field name (e.g., `'block'`)
- For combo keys: The concatenated field name (e.g., `'memoryBlockPort'` = memoryBlock + port)
- For dataGroup tables: Inherited from parent (e.g., `'interface_type'`)

#### `storage_key_field_qualified: Optional[str]`
The qualified field name (storage_key_field + 'Key') that stores the contextualized key value.
- Precomputed during schema validation to avoid string manipulation at runtime
- Used for efficient lookups during database loading
- Contains the full qualified key: `{storage_key_value}/{context}` (e.g., `'apb/_a2csystem'`)
- Example: If `storage_key_field = 'interface_typemodport'`, then
  `storage_key_field_qualified = 'interface_typemodportKey'`

#### `parent_storage_key_field: Optional[str]`
The parent table's unqualified storage key field name.
- Used by nested tables to reference parent's key
- Enables efficient parent-child lookups during loading
- Example: For `modportGroups` nested under `modports`, value is `'interface_typemodport'`

#### `anchor_field: Optional[str]`
The field name that captures the YAML anchor (the dict key the user types).
- For simple keys: Same as storage_key_field
- For collapsed tables with anchor type: Stores the YAML structure key
- Used for reconstructing user-friendly nested dict structure
- Example: In `modports: {src: {...}}`, anchor_field `'modport'` captures `'src'`

### `set_parent_key_chain(parent_keys: List[str], parent_storage_key: Optional[str])`

Called during schema validation to set up parent context.

**Arguments**:
- `parent_keys`: List of unqualified parent key field names (e.g., `['interface_type', 'modport']`)
- `parent_storage_key`: Parent's storage key field name (e.g., `'interface_typemodport'`)

**Effect**: Automatically creates `outer` fields for each parent key and sets up parent tracking.

### `set_key(field_name: str, is_combo: bool, combo_sources: List[str])`

Sets up the key field(s) for this node.

**Arguments**:
- `field_name`: Name of the key field
- `is_combo`: True if composite key defined via `_key` directive
- `combo_sources`: List of fields that compose the combo key (if applicable)

**Effect**: Creates key field, qualified key field, and handles combo key logic.

### `build_storage_key(row: dict) -> str`

Builds the composite storage key for a database row.

**Arguments**:
- `row`: Database row dict with all key field values

**Returns**: Qualified storage or grouping key. For a multi-entry nested table,
this is its qualified parent storage key (e.g., `'apbsrc/_a2csystem'`).

**Used During**: Database loading (`projectOpen.loadTable()`)

**Example**:
```python
# For modportGroups row
row = {
    'interface_type': 'apb',
    'modport': 'src',
    'modportGroup': 'inputs',
    'interface_typemodportKey': 'apbsrc/_a2csystem',
    'interface_typemodportmodportGroupKey': 'apbsrcinputs/_a2csystem',
    '_context': '_a2csystem'
}
node.build_storage_key(row)
# Returns: 'apbsrc/_a2csystem'
```

### `get_parent_storage_key_field_name() -> Optional[str]`

Returns the field name containing the parent's storage key.

**Returns**: Parent storage key field name with `Key` suffix (e.g.,
`'interface_typemodportKey'`), or `None` for top-level tables

**Used During**: Database loading to build `data_by_parent` index

**Example**:
```python
node = schema.get_node('interface_defsmodportsmodportGroups')
node.get_parent_storage_key_field_name()
# Returns: 'interface_typemodportKey'
```

### `get_yaml_storage_key(row_dict: dict) -> str`

Extracts the storage key from a processed YAML row.

**Arguments**:
- `row_dict`: Processed row dict from `processSimple()`

**Returns**: Storage key value (e.g., `'blockBTable1port1'` for combo key)

**Used During**: YAML processing (`projectCreate`)

## Best Practices

### 1. Naming Conventions
- **Tables**: Lowercase, descriptive (e.g., `blocks`, `connections`)
- **Keys**: Singular form of table name (e.g., `block`, `connection`)
- **Nested Tables**: Concatenate parent + field (e.g., `blocksparams`)

### 2. Key Design
- **Simple Keys**: Use when YAML anchor = database key
- **Composite Keys**: Use for many-to-many or when context needed
- **Anchor Fields**: Use for collapsed tables to preserve YAML structure

### 3. When to Use `collapsed`
- YAML readability requires inline data
- Logical structure is still hierarchical
- Need to preserve YAML anchor in separate field
- **Always pair with `anchor` field type** for proper key handling

### 4. Context Management
- Use `_a2csystem` for system-wide definitions
- Use `yamlFile` for project-specific definitions
- `lookupInScope` walks the include chain of the scope and falls back to `_a2csystem`
- Validators resolve in the referring row's own scope; omit `scope` for that include-chain default and reserve `scope: global` for signed-off cross-context checks

### 5. Validation Strategy
- Use `_validate` with `values` for enums
- Use `_validate` with `section` for referential integrity
- Omit `scope` for the referring row's include-chain scope (the default); `scope: yamlFile` is not a special value, and `scope: global` requires architect signoff
- Use `scope: project` only to reference a `projectScope` section, and always when referencing one
- Express optional references by marking the field `optional`/`optionalConst` (or via the special-value bypass); `validateForeignKey`/`lookupInScope` return `(None, None)` on a miss and the caller decides whether that is an error

### 6. Avoiding Common Pitfalls
- **Don't** use `itemkey` in new code (use `anchor` parameter name)
- **Don't** conflate YAML anchor with database key in collapsed tables
- **Don't** forget to mark nested tables with `multiple` attribute (unless it's a dataGroup)
- **Don't** add explicit `key` field to dataGroup tables - they inherit from parent automatically
- **Don't** use `_key` directive in non-collapsed tables (unnecessary complexity)
- **Don't** access nested tables using flat table names in code (use hierarchical access: `data['parent'][key]['child']` not `data['parentchild'][key]`)
- **Don't** manually populate `contextKey` fields - they're auto-populated when base field is processed
- **Do** use qualified keys for database lookups (`type/context`)
- **Do** include `outerkey` fields in nested tables (automatic for parent keys via `set_parent_key_chain`)
- **Do** use dataGroup for a nested group with at most one row per parent
- **Do** test schema changes with database rebuild

## Debugging Schema Issues

### Symptom: "Field not found in schema"
- **Cause**: Field in YAML not defined in schema
- **Fix**: Add field to schema or remove from YAML

### Symptom: "Required field missing"
- **Cause**: YAML missing a `required` field
- **Fix**: Add field to YAML or change schema to `optional`

### Symptom: Data not in database
- **Cause**: Usually `collapsed` attribute without proper key handling
- **Fix**: Add `anchor` field type and composite key with `_key`

### Symptom: KeyError on qualified key lookup
- **Cause**: Looking for `type/context` but data stored with different context
- **Fix**: Check `_context` field in database, verify context handling

### Symptom: Nested data appearing at wrong level
- **Cause**: Missing or incorrect `collapsed` attribute
- **Fix**: Review YAML structure vs. desired database schema

### Symptom: Composite key malformed
- **Cause**: `_key` fields not properly ordered or typed
- **Fix**: Ensure `_key` references existing fields with correct types

## Extension Points

### Adding New Field Types
1. Add to `valid_field_types` in `schema.py`
2. Add handling in `processSimple` in `processYaml.py`
3. Document behavior and use cases
4. Add tests for new type

### Adding New Attributes
1. Update attribute checking in `processSubTable`
2. Implement behavior in processing logic
3. Document interaction with existing attributes
4. Add tests for edge cases

### Adding New Validators
1. Define in schema using `_validate`
2. Implement custom validation logic if needed
3. Omit `scope` for the referring row's include chain; reserve `scope: global` for signed-off cross-context checks
4. Resolve via `validateForeignKey`/`lookupInScope`, which return `(None, None)` on a miss; decide in the caller whether a miss is an error

## Future Enhancements

Potential improvements to the schema system:

1. **Schema Versioning**: Support multiple schema versions for backward compatibility
2. **Type System**: Strong typing beyond const/optional/required
3. **Constraints**: Min/max values, string patterns, etc.
4. **Computed Fields**: More sophisticated expressions
5. **Migrations**: Automatic database schema updates
6. **Introspection**: Runtime query of schema structure
7. **Documentation Generation**: Auto-generate docs from schema
8. **IDE Support**: JSON Schema export for YAML validation

## Conclusion

The schema system provides a powerful, declarative way to define configuration structure. Key principles:

- **Separation of concerns**: YAML structure vs. database structure (flat tables for SQL, hierarchical dicts for code)
- **Explicit is better than implicit**: Use `anchor` field type for clarity in collapsed tables
- **Context awareness**: Qualified keys enable proper scoping and multi-context data
- **Automatic key management**: `storage_key_field_qualified` precomputed, contextKey fields pre-populated
- **Dual storage for efficiency**: Multi-entry tables maintain both flat and grouped indexes
- **Flexible nesting**: DataGroup for at most one row per parent, multiple for 1-to-many relationships
- **Extensibility**: Auto functions and post-processing for custom logic
- **Validation**: Built-in checks for data integrity with fail-fast error handling

By following these specifications and best practices, you can effectively define, validate, and process complex hierarchical configuration data.
