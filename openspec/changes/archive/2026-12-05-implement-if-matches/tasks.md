# Tasks

## 1. Database module changes

- [x] 1.1 Add `"branch-tgt": ReadOnly[int]` to InstAttribute TypedDict in src/database/instr_db.py
- [x] 1.2 Add `"branch-tgt"` to InstructionDatabase.ATTR_NAMES frozenset in src/database/instr_db.py
- [x] 1.3 Parse branch-tgt as integer in first Instruction construction in get_doc_instrs(), raise ValueError if invalid
- [x] 1.4 Parse branch-tgt as integer in second Instruction construction in get_doc_instrs(), raise ValueError if invalid
- [x] 1.5 Add unit tests in src/database/test_instr_db.py for branch-tgt parsing with valid integer, missing branch-tgt, and invalid non-integer branch-tgt values
- [x] 1.6 Run mypy src/database/instr_db.py and verify all type annotations pass

## 2. Scraper module changes

- [x] 2.1 Update compare_attrs() in src/scraper/rudn_scraper.py to exclude both "tag" and "branch-tgt" from attribute comparison
- [x] 2.2 Replace for-loop with index-based while loop in process_page(), using step_to_index dictionary for step-to-index lookup
- [x] 2.3 Implement IF_MATCHES execution logic: check for element presence with retry logic, advance pc on match, jump to branch-tgt on no match
- [x] 2.4 Add max_steps guard (len(instructions) * 2) to prevent infinite loops and raise RuntimeError if exceeded
- [x] 2.5 Add branch-tgt validation: raise ValueError if missing in IF_MATCHES instruction, raise ValueError if branch-tgt references non-existent step
- [x] 2.6 Run mypy src/scraper/rudn_scraper.py and verify all type annotations pass

## 3. Test coverage

- [x] 3.1 Add test in src/scraper/test_rudn_scraper.py for IF_MATCHES with element found: verify pc advances to next instruction
- [x] 3.2 Add test in src/scraper/test_rudn_scraper.py for IF_MATCHES with element not found: verify pc jumps to branch-tgt step
- [x] 3.3 Add test in src/scraper/test_rudn_scraper.py for IF_MATCHES with missing branch-tgt: verify ValueError is raised
- [x] 3.4 Add test in src/scraper/test_rudn_scraper.py for IF_MATCHES with invalid branch-tgt: verify ValueError is raised
- [x] 3.5 Add test in src/scraper/test_rudn_scraper.py for infinite-loop protection: verify RuntimeError is raised when max_steps is exceeded
- [x] 3.6 Run pytest src/database/test_instr_db.py and src/scraper/test_rudn_scraper.py and verify all tests pass

## 4. Verification

- [x] 4.1 Run mypy on entire src/python directory and verify all type checks pass
- [x] 4.2 Run pytest on entire src/python directory and verify all tests pass
- [x] 4.3 Verify GPL-3.0-or-later license headers and Russian docstrings are preserved in all modified files

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
