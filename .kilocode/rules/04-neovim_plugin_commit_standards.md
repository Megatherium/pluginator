# Neovim Plugin Conventional Commit Standards

This document outlines the conventional commit standards for Neovim plugin development, based on the [Conventional Commits specification](https://www.conventionalcommits.org/en/v1.0.0/).

## Commit Message Format

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### Structure Elements

- **type**: The category of change (required)
- **scope**: The area of the codebase affected (optional)
- **description**: Brief description of the change (required)
- **body**: Detailed explanation (optional)
- **footer**: Additional information like breaking changes (optional)

## Commit Types

### Primary Types

- **`feat`**: A new feature or enhancement
- **`fix`**: A bug fix
- **`docs`**: Documentation changes
- **`style`**: Code style changes (formatting, semicolons, etc.)
- **`refactor`**: Code refactoring without changing functionality
- **`test`**: Adding or modifying tests
- **`chore`**: Maintenance tasks, build changes, etc.

### Plugin-Specific Types

- **`perf`**: Performance improvements
- **`ci`**: CI/CD pipeline changes
- **`build`**: Build system or dependency changes
- **`revert`**: Reverting previous commits

## Scopes for Neovim Plugins

Use scopes to indicate which part of the plugin is affected:

- **`core`**: Core plugin functionality
- **`api`**: API or interface changes
- **`config`**: Configuration handling
- **`ui`**: User interface components
- **`lsp`**: LSP integration
- **`completion`**: Autocompletion features
- **`commands`**: User commands
- **`mappings`**: Key mappings
- **`autocmds`**: Autocommands
- **`utils`**: Utility functions
- **`tests`**: Test files
- **`docs`**: Documentation files

## Examples

### Feature Commits
```
feat(core): add support for multiple filetypes in syntax highlighting

Add filetype detection for .lua, .vim, and .fnl files with automatic
syntax highlighting based on file extension.

Closes #123
```

```
feat(mappings): implement custom keymap for plugin toggle

Add <leader>pt mapping to toggle plugin on/off with visual feedback.
Supports both normal and visual modes.
```

### Fix Commits
```
fix(autocmds): prevent duplicate autocmd registration

Fix issue where BufEnter autocmds were registered multiple times
when plugin was reloaded, causing performance degradation.
```

```
fix(config): handle nil user config gracefully

Prevent errors when user config table is nil by providing
sensible defaults for all configuration options.
```

### Documentation Commits
```
docs(readme): update installation instructions for Packer

Add step-by-step guide for installing with Packer plugin manager
including required dependencies and configuration examples.
```

```
docs(api): document new callback function signatures

Update API documentation with examples for the new async callback
functions introduced in v2.0.0.
```

### Refactoring Commits
```
refactor(utils): extract common validation logic to separate module

Move filetype and option validation functions to utils/validation.lua
to improve code reusability and maintainability.
```

### Test Commits
```
test(integration): add tests for plugin initialization

Add comprehensive integration tests covering plugin setup, configuration
loading, and basic functionality verification.
```

### Breaking Changes
```
feat!(api): change callback signature to use table arguments

BREAKING CHANGE: Callback functions now receive a single table argument
instead of multiple parameters. Update your code accordingly.

Migration guide:
- Old: callback(bufnr, filetype)
- New: callback({bufnr = bufnr, filetype = filetype})
```

## Rules and Guidelines

### General Rules
1. **Use imperative mood**: "Add feature" not "Added feature"
2. **Keep first line under 72 characters**: For clean log display
3. **Capitalize first word**: Start description with capital letter
4. **No period at end**: Omit trailing period in description
5. **Be specific**: Describe what changed, not how it was changed

### Scope Usage
1. **Use lowercase**: Scopes should be lowercase
2. **Be specific**: Choose scopes that clearly indicate affected area
3. **Consistent naming**: Use same scope names across commits
4. **Optional but recommended**: Include scope when it adds clarity

### Body and Footer
1. **Separate with blank line**: Body should be separated from header
2. **Explain why and how**: Provide context for complex changes
3. **Reference issues**: Use "Closes #123" or "Fixes #456" format
4. **Breaking changes**: Use "BREAKING CHANGE:" footer for major changes

### Special Cases
1. **Revert commits**: Use `revert:` type with reference to reverted commit
2. **Merge commits**: Avoid conventional format for merge commits
3. **WIP commits**: Use `WIP:` prefix for work-in-progress commits
4. **Hotfixes**: Use `fix:` type with `hotfix` scope if needed

## Version Release Mapping

Commits automatically determine version bumps:

- **`fix:`** → PATCH version (0.0.1)
- **`feat:`** → MINOR version (0.1.0)
- **`BREAKING CHANGE`** → MAJOR version (1.0.0)

## Tools and Integration

### Neovim Plugins for Conventional Commits
- **[csc.nvim](https://github.com/yus-works/csc.nvim)**: Intelligent scope autocompletion
- **[telescope-cc.nvim](https://github.com/olacin/telescope-cc.nvim)**: Telescope integration
- **[cmp-conventionalcommits](https://github.com/davidsierradz/cmp-conventionalcommits)**: nvim-cmp source

### Commitizen Integration
```lua
-- Example integration with commitizen
vim.api.nvim_create_user_command('Cz', function()
  vim.cmd('!git cz')
end, {})
```

### Git Hooks
Consider using [husky](https://github.com/typicode/husky) or [commitlint](https://github.com/conventional-changelog/commitlint) for commit message validation.

## Benefits

1. **Automated Changelog**: Generate changelogs from commit messages
2. **Semantic Versioning**: Automatic version bumping based on commit types
3. **Better Git History**: Clear, searchable commit history
4. **Team Consistency**: Standardized commit format across contributors
5. **Release Automation**: Tools can automatically create releases

## Migration

If migrating an existing project:

1. Start using conventional commits for new commits
2. Gradually refactor old commits when rebasing
3. Update contributing guidelines
4. Train team members on the new format
5. Consider using tools to validate commit messages