# instruction-execution Specification

## Purpose

Provides conditional branching and control flow in scraping instructions, allowing instructions to skip or jump to different execution steps based on the presence or absence of matching HTML elements.

## Requirements

### Requirement: System supports IF_MATCHES mnemonic with branch-tgt attribute

The system SHALL support the IF_MATCHES mnemonic (instruction enum value 3) that performs conditional branching based on element matching.

#### Scenario: Branch when matching element exists
- **WHEN** the scraper processes an instruction with `inst=Mnemonic.IF_MATCHES` and at least one HTML element matches the specified tag and attributes
- **THEN** the scraper advances to the next instruction (incrementing the program counter)

#### Scenario: Skip to branch target when no matching element exists
- **WHEN** the scraper processes an instruction with `inst=Mnemonic.IF_MATCHES`, no HTML element matches the specified tag and attributes, and the instruction has a valid `branch-tgt` attribute
- **THEN** the scraper jumps to the instruction at the step number specified in `branch-tgt`

#### Scenario: Raise error when branch-tgt is missing
- **WHEN** the scraper processes an instruction with `inst=Mnemonic.IF_MATCHES` without a `branch-tgt` attribute
- **THEN** the scraper raises a clear `ValueError` indicating that the branch target is required

#### Scenario: Raise error when branch-tgt references invalid step
- **WHEN** the scraper processes an instruction with `inst=Mnemonic.IF_MATCHES` and `branch-tgt` references a step number that does not exist in the instruction sequence
- **THEN** the scraper raises a `ValueError` indicating the invalid branch target

#### Scenario: Handle stale element references safely
- **WHEN** the scraper searches for elements matching IF_MATCHES criteria and encounters a `StaleElementReferenceException`
- **THEN** the scraper catches the exception and retries the search up to the configured number of attempts (default 2)

#### Scenario: Protect against infinite loops
- **WHEN** the scraper executes instructions with IF_MATCHES and potential backward jumps
- **THEN** the scraper enforces a maximum number of executed steps (default implementation-specific value) to prevent infinite loops

### Requirement: Database models support branch-tgt attribute

The database SHALL support storing and retrieving the branch-tgt attribute for instructions.

#### Scenario: Parse branch-tgt as integer from database
- **WHEN** the scraper retrieves instructions from the database
- **THEN** the branch-tgt attribute is parsed as an integer and stored in the instruction's attributes

#### Scenario: Ignore branch-tgt in element comparison
- **WHEN** the scraper compares HTML elements against instruction attributes for IF_MATCHES
- **THEN** the branch-tgt attribute is excluded from the comparison (control-flow attributes do not match against HTML attributes)

### Requirement: Instruction execution uses index-based control flow

The scraper SHALL use index-based execution with instruction jumping to support IF_MATCHES.

#### Scenario: Program counter jumps to branch target
- **WHEN** IF_MATCHES condition is not met and branch-tgt is valid
- **THEN** the program counter (index) jumps to the instruction at the branch-tgt step number

#### Scenario: Program counter advances normally
- **WHEN** IF_MATCHES condition is met (element found)
- **THEN** the program counter increments normally to the next instruction

#### Scenario: Control flow attributes excluded from HTML matching
- **WHEN** comparing elements against IF_MATCHES attributes
- **THEN** both branch-tgt and tag are excluded from attribute comparison (only data attributes like class, id, text, data-editor are compared)
