# Design

## Context

The database schema defines the `IF_MATCHES` mnemonic (instruction enum value 3) with a `branch-tgt` attribute for conditional branching. This functionality is completely unimplemented in the scraper, making it a dead feature. The scraper currently uses a simple for-loop for instruction execution, which cannot support jumping to arbitrary instruction steps.

Current state:
- Database schema already supports `branch-tgt` attribute
- Mnemonic enum already has IF_MATCHES defined
- InstructionDatabase.get_doc_instrs() parses attributes but ignores branch-tgt
- Scraper.process_page() uses a for-loop that cannot jump to arbitrary steps

## Goals / Non-Goals

**Goals:**
- Implement IF_MATCHES mnemonic with conditional branching logic
- Add branch-tgt attribute support to database models
- Replace for-loop with index-based while loop for control flow
- Add infinite-loop protection
- Add comprehensive tests for new behavior

**Non-Goals:**
- Adding other mnemonics beyond IF_MATCHES
- Modifying database schema (already supports branch-tgt)
- Changing the basic scraping flow for other mnemonics
- Adding retry logic for failed downloads
- Implementing other control-flow mechanisms (loops, conditionals)

## Decisions

### 1. Index-based execution with while loop

**Decision:** Replace the for-loop with an index-based while loop using a `step -> index` lookup dictionary.

**Rationale:**
- Enables jumping to arbitrary instruction steps
- Clear program counter semantics
- Easier to implement branching logic
- More explicit than manipulating the loop variable in a for-loop

**Alternatives considered:**
- *For-loop with continue/break:* Cannot jump backward to arbitrary steps
- *Recursive instruction execution:* Risk of stack overflow for deep nesting
- *State machine with manual counter:* More complex than index-based approach

**Implementation:**
```python
instructions = db.get_doc_instrs(page.idx)
step_to_index = {inst.step: i for i, inst in enumerate(instructions)}
pc = 0  # program counter (index)
max_steps = len(instructions) * 2  # guard against infinite loops

while pc < len(instructions) and steps_executed < max_steps:
    instruction = instructions[pc]
    # execute instruction
    if action is Mnemonic.IF_MATCHES:
        if element_found:
            pc += 1  # advance to next instruction
        else:
            branch_step = int(attrs["branch-tgt"])
            if branch_step not in step_to_index:
                raise ValueError(f"Invalid branch target: {branch_step}")
            pc = step_to_index[branch_step]  # jump to branch target
    else:
        pc += 1  # normal instruction
    steps_executed += 1
```

### 2. Maximum executed steps guard

**Decision:** Enforce a maximum number of executed steps to prevent infinite loops from backward jumps.

**Rationale:**
- IF_MATCHES with backward jumps can create infinite loops (e.g., step 1 checks for element, jumps to step 1 if absent)
- Prevents resource exhaustion and hangs
- Simple and effective protection

**Alternatives considered:**
- *Loop detection:* Track visited steps, more complex
- *Instruction count limit per page:* Similar to max steps but less precise
- *No protection:* Too risky, could hang indefinitely

**Implementation:**
- Default max_steps = len(instructions) * 2 (conservative)
- Could be made configurable via CLI argument
- Raise exception if limit exceeded (indicates bug or infinite loop)

### 3. branch-tgt in InstAttribute TypedDict

**Decision:** Add `"branch-tgt": ReadOnly[int]` to the `InstAttribute` TypedDict.

**Rationale:**
- Type-safe representation of the branch-tgt attribute
- Clear that branch-tgt is an integer (step number)
- Maintains consistency with other attributes

**Alternatives considered:**
- *String attribute:* Type system wouldn't enforce integer type
- *Separate dictionary:* More complex, harder to use

**Implementation:**
```python
InstAttribute = TypedDict(
    "InstAttribute",
    {
        "tag": ReadOnly[str],
        "id": ReadOnly[str],
        "class": ReadOnly[frozenset[str]],
        "text": ReadOnly[str],
        "data-editor": ReadOnly[str],
        "branch-tgt": ReadOnly[int],  # NEW
    },
    total=False,
)
```

### 4. branch-tgt parsing in get_doc_instrs()

**Decision:** Parse branch-tgt as integer and raise ValueError if invalid in both locations where Instruction instances are constructed.

**Rationale:**
- Type safety: branch-tgt must be a valid integer
- Clear error messages for invalid data
- Fail fast if database contains invalid data

**Alternatives considered:**
- *Convert to int with default:* Hides errors, incorrect behavior
- *Ignore invalid branch-tgt:* Silent failure, confusing behavior
- *Raise exception only for missing:* Partial validation

**Implementation:**
```python
branch_tgt = attrs.get("branch-tgt", "")
if branch_tgt:
    try:
        branch_tgt_int = int(branch_tgt)
    except ValueError:
        logger.warning("Invalid branch-tgt value: %s", branch_tgt)
        # Optionally skip this instruction or raise error
```

### 5. Control-flow attributes excluded from element comparison

**Decision:** Exclude both `tag` and `branch-tgt` from attribute comparison in `compare_attrs()`.

**Rationale:**
- `tag` is handled separately by the calling code (find_elements by tag)
- `branch-tgt` is a control-flow attribute, not a data attribute
- Prevents confusion and incorrect matching

**Alternatives considered:**
- *Include tag:* Would require filtering out tag in calling code
- *Include branch-tgt:* Makes no sense to match against HTML elements

**Implementation:**
```python
def compare_attrs(attrs: InstAttribute, elem: WebElement) -> bool:
    return all(
        attrs["class"] <= frozenset((elem.get_attribute(name) or "").split())
        if name == "class"
        else elem.get_attribute(name) == value
        for name, value in attrs.items()
        if name != "tag" and name != "branch-tgt"  # EXCLUDE CONTROL-FLOW ATTRS
    )
```

### 6. Stale element reference handling

**Decision:** Use the existing retry pattern with up to 2 attempts for IF_MATCHES element search.

**Rationale:**
- Consistent with existing EXTRACT_SUBTREE implementation
- Handles dynamic HTML where elements may be removed
- Simple and effective

**Alternatives considered:**
- *No retry:* Would fail on stale elements, poor user experience
- *More retries:* Could slow down execution unnecessarily

## Risks / Trade-offs

### Risk: Infinite loops from backward jumps

**Mitigation:**
- Maximum executed steps guard (default: instructions * 2)
- Clear error message if limit exceeded
- Tests verify loop detection

**Trade-off:** Conservative limit may cause false positives if legitimate branching requires many steps. Solution: Make max_steps configurable.

### Risk: Invalid branch-tgt in database

**Mitigation:**
- Parse and validate branch-tgt as integer
- Raise clear ValueError if invalid
- Tests verify error handling

**Trade-off:** Silent failure (logging warning) or exception? Chose warning for flexibility, but could be made strict.

### Risk: Stale element references

**Mitigation:**
- Retry pattern with 2 attempts
- Catch StaleElementReferenceException
- Tests verify retry behavior

**Trade-off:** Adds overhead but necessary for dynamic content.

### Risk: Breaking existing behavior

**Mitigation:**
- IF_MATCHES is currently unimplemented, so no existing behavior changes
- Only affects new functionality
- Comprehensive tests ensure correctness

**Trade-off:** None - this is a new feature.

## Migration Plan

1. **Database:** No migration needed - branch-tgt already supported in schema
2. **Code:** Update three files:
   - `src/database/instr_db.py`: Add branch-tgt to TypedDict and parsing logic
   - `src/scraper/rudn_scraper.py`: Implement IF_MATCHES execution and index-based loop
   - Tests: Add tests to `test_instr_db.py` and `test_rudn_scraper.py`
3. **Deployment:** No special deployment steps - pure code changes
4. **Rollback:** Simple revert of three files, no data migration

## Open Questions

1. **What should the default max_steps value be?**
   - Current decision: `len(instructions) * 2` (conservative)
   - Could be configurable via CLI argument
   - Should be documented in design

2. **Should branch-tgt validation be strict or lenient?**
   - Current decision: Lenient (warning on invalid values)
   - Alternative: Strict (raise exception)
   - Affects user experience if database has errors

3. **Should IF_MATCHES retry count be configurable?**
   - Current decision: Hardcoded to 2 attempts
   - Alternative: Configurable via instruction attribute or CLI
   - Trade-off: Complexity vs. flexibility
