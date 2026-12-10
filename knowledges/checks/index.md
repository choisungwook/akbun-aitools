# Checks

* [check.sh](check.md) - Single entry: runs every check below plus lint, types, import boundaries, tests, selftests, proofs and (full) mutation testing with pinned tools
* [validate_plugins.py](validate-plugins.md) - Checks the three manifest versions match and bump +1, SKILL.md frontmatter name, README list and tables, and the manual_draw list
* [validate_editvideo.py](validate-editvideo.md) - Checks akbun-editvideo frontmatter, manual, glossary, links, manifest and defaultPrompt consistency
* [check_pr_body.py](check-pr-body.md) - Checks the PR body verification table, risk tier line and 40-line limit
