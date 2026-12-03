# Claude Code plugins

A small marketplace of Claude Code plugins.

| Plugin        | What it does                                                                                              |
| ------------- | --------------------------------------------------------------------------------------------------------- |
| `md-tables`   | After every Edit or Write of a `.md` file, aligns its Markdown tables so the source reads well.           |
| `my-skills`   | Personal skills: backlog keeping, remediation plans, project inception, codebase audits, plugin releases. |
| `superpowers` | [obra/superpowers](https://github.com/obra/superpowers), listed here so one marketplace installs all.     |

## Install

At the prompt of a terminal session, one plugin at a time:

```
/plugin install md-tables --marketplace mueslipolo/claude-plugins
/plugin install my-skills --marketplace mueslipolo/claude-plugins
/plugin install superpowers --marketplace mueslipolo/claude-plugins
```

From a shell: the same with `claude plugin install …`.

## In every new machine or sandbox, without typing anything

Put both keys in the user settings it starts with (`~/.claude/settings.json`). `extraKnownMarketplaces` makes this
marketplace known; `enabledPlugins` turns each plugin on. It needs network access to GitHub.

```json
{
  "extraKnownMarketplaces": {
    "mueslipolo-plugins": { "source": { "source": "github", "repo": "mueslipolo/claude-plugins" } }
  },
  "enabledPlugins": {
    "md-tables@mueslipolo-plugins": true,
    "my-skills@mueslipolo-plugins": true,
    "superpowers@mueslipolo-plugins": true
  }
}
```

Plugin skills are named with the plugin's prefix (`my-skills:backlog-keeper`, `superpowers:brainstorming`); typing
`/backlog-keeper` still works.

## md-tables

- Needs `python3` (standard library only).
- Aligns every table of the edited file: pads cells to the widest one (display width, so wide and accented characters
  line up), keeps alignment colons, completes short rows, never touches fenced code.
- Never fails an edit: a file it cannot read is left as it is.
- By hand: `python3 plugins/md-tables/scripts/align_md_tables.py [--check] FILE ...` (`--check` changes nothing and
  exits 1 when a table is not aligned, for a test or CI step).
- Tests: `python3 -m unittest discover -s plugins/md-tables/tests`.

## my-skills

One folder per skill under `plugins/my-skills/skills/`: `backlog-keeper`, `implementation-plan`, `new-project`,
`plugin-release`, `vibe-audit`. To release a change, ask for `plugin-release`: it picks the version bump, keeps
`plugin.json`, `marketplace.json` and this README in step, runs the checks, commits, and pushes when you say so. Then
`/plugin update my-skills` where you use it.

- Check by hand: `python3 plugins/my-skills/skills/plugin-release/scripts/check_release.py [--base REF]` (changes
  nothing, exits 1 on a problem).
- Tests: `python3 -m unittest discover -s plugins/my-skills/tests`.

### Order with superpowers

Superpowers' `using-superpowers` asks for a skill before any answer, so the rule "a feature request goes to
`backlog-keeper` first, `brainstorming` runs inside one task" only holds if it is loaded early. Put this in your
`CLAUDE.md` (project or `~/.claude/CLAUDE.md`):

```markdown
For a new feature or "what's next?", run backlog-keeper first. It chooses the task; superpowers brainstorming,
writing-plans and TDD then run inside that one task. After a long audit, implementation-plan feeds the backlog.
```

## superpowers

Fetched from its own repository at install and update time; nothing of it is copied here. Its licence and authorship are
those of [obra/superpowers](https://github.com/obra/superpowers).
