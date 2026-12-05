# Proposal

## Why

The database schema defines the `IF_MATCHES` mnemonic (instruction enum value 3) with a `branch-tgt` attribute for conditional branching, but this functionality is completely unimplemented in the scraper. This makes the instruction a dead feature that cannot be used, limiting the flexibility of scraping instructions and preventing users from creating complex branching logic.

## What Changes

- **Implement IF_MATCHES mnemonic** in the web scraper's instruction execution engine
- **Add branch-tgt attribute support** to the database models and parsing logic
- **Replace for-loop with index-based while loop** to enable instruction jumping
- **Add infinite-loop protection** with a maximum executed steps guard
- **Add comprehensive tests** for the new branching behavior

## Capabilities

### New Capabilities

- `instruction-execution`: Conditional branching and control flow in scraping instructions, allowing instructions to skip or jump to different steps based on element presence.

### Modified Capabilities

None - this is a new capability introduction.

## Impact

- **Database module** (`src/database/instr_db.py`): Add `branch-tgt` to attribute types and parsing logic
- **Scraper module** (`src/scraper/rudn_scraper.py`): Implement IF_MATCHES execution, replace for-loop with while loop, add max steps guard
- **Tests** (`src/database/test_instr_db.py`, `src/scraper/test_rudn_scraper.py`): Add tests for branch-tgt parsing and IF_MATCHES behavior
- **SQL data** (`src/sql/instr_data.sql`): No changes needed - schema already supports branch-tgt
