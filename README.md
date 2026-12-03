# Claude Code plugins

A small marketplace of Claude Code plugins.

| Plugin      | What it does                                                                                    |
| ----------- | ----------------------------------------------------------------------------------------------- |
| `md-tables` | After every Edit or Write of a `.md` file, aligns its Markdown tables so the source reads well. |

## Install

At the prompt of a terminal session:

```
/plugin install md-tables --marketplace mueslipolo/claude-plugins
```

From a shell:

```
claude plugin install md-tables --marketplace mueslipolo/claude-plugins
```

## In every new sandbox, without typing anything

Add both keys to the user settings each sandbox starts with (`~/.claude/settings.json`), for example in its image or setup
script. `extraKnownMarketplaces` makes the marketplace known; `enabledPlugins` turns the plugin on. The sandbox needs
network access to GitHub.

```json
{
  "extraKnownMarketplaces": {
    "mueslipolo-plugins": { "source": { "source": "github", "repo": "mueslipolo/claude-plugins" } }
  },
  "enabledPlugins": { "md-tables@mueslipolo-plugins": true }
}
```

## md-tables

- Needs `python3` (standard library only).
- Aligns every table of the edited file: pads cells to the widest one (display width, so wide and accented characters
  line up), keeps alignment colons, completes short rows, never touches fenced code.
- Never fails an edit: a file it cannot read is left as it is.
- By hand: `python3 plugins/md-tables/scripts/align_md_tables.py [--check] FILE ...` (`--check` changes nothing and
  exits 1 when a table is not aligned, for a test or CI step).
- Tests: `python3 -m unittest discover -s plugins/md-tables/tests`.
