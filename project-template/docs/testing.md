# Testing

How to verify work. Coverage lives in `../CURRENT_VERSION.md`; the latest
result lives in `../CURRENT_WORKING_STATUS.md`.

## Commands

```bash
{{default test command}}
python tools/check_docs.py
```

The default test command spends no money and touches no real accounts.

## Live tests

{{How to run tests against real services, how they are labeled, and what they
may cost. Keep them separate from the default command.}}

## What each kind of change needs

- Pure logic or policy: unit tests.
- A public interface: contract tests run against every implementation.
- A persistence schema: a migration and migration tests.
- An external channel: parsing, verification, deduplication, and degradation
  tests, plus a field-test plan.
- Authorization or privacy: negative tests proving forbidden access fails.
- An optional capability: a boot test with it disabled.

## Recording results

After a change, record in `../CURRENT_WORKING_STATUS.md`: the exact command,
pass/fail, what was not tested, and whether anything ran against real services.
