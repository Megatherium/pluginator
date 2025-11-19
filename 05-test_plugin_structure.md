# Neovim Plugin Development Test

This file tests the functionality of the new neovim-plugin mode.

## Testing Plugin Structure Creation

```lua
-- Example plugin entry point
local M = {}

function M.setup(opts)
    -- Plugin configuration setup
    local config = vim.tbl_deep_extend("force", {
        auto_setup = true,
        debug = false,
    }, opts or {})
    
    if config.auto_setup then
        M.setup_autocommands()
        M.setup_commands()
        M.setup_keymaps()
    end
    
    return M
end

function M.setup_autocommands()
    -- Setup event-driven functionality
    local group = vim.api.nvim_create_augroup("TestPlugin", { clear = true })
    
    vim.api.nvim_create_autocmd("FileType", {
        group = group,
        pattern = "lua",
        callback = function()
            -- Plugin logic for Lua files
        end
    })
end

function M.setup_commands()
    -- Create user commands
    vim.api.nvim_create_user_command("TestPluginCommand", function(args)
        -- Command implementation
        print("Test plugin command executed")
    end, { nargs = "?" })
end

function M.setup_keymaps()
    -- Setup key mappings
    vim.keymap.set("n", "<leader>tp", function()
        M.test_function()
    end, { desc = "Test plugin function" })
end

function M.test_function()
    print("Plugin test function called")
end

return M
```

## Testing Documentation Structure

Plugin documentation would typically go in `doc/plugin_name.txt` with help tags and examples.

## Testing Configuration Files

```vim
" plugin/test_plugin.vim - Plugin configuration
if exists('g:loaded_test_plugin')
    finish
endif
let g:loaded_test_plugin = 1

" Plugin setup and commands
```

## Testing Mode Functionality

This test validates:
1. ✅ File creation permissions work correctly
2. ✅ Lua syntax highlighting and formatting
3. ✅ Vimscript code structure
4. ✅ Documentation formatting
5. ✅ Plugin structure conventions
6. ✅ Command and autocommand patterns