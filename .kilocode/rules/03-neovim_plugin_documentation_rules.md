# Neovim Plugin Development Documentation Rules

This document provides comprehensive links and references for Neovim plugin development documentation, organized by category for easy access during development.

## Official Neovim Documentation

### Core API and Development
- **Neovim API Reference**: [`:help api`](https://neovim.io/doc/user/api.html) - Complete API documentation for Lua and Vimscript interfaces
- **Development Guide**: [`:help develop`](https://neovim.io/doc/user/develop.html) - Official development documentation and guidelines
- **Plugin Architecture**: [`:help plugins`](https://neovim.io/doc/user/plugins.html) - Plugin system documentation and best practices
- **Lua in Neovim**: [`:help lua`](https://neovim.io/doc/user/lua.html) - Lua integration and scripting guide
- **Vimscript Reference**: [`:help vimscript`](https://neovim.io/doc/user/vimscript.html) - Vimscript documentation for legacy compatibility

### User Documentation
- **General Help**: [`:help`](https://neovim.io/doc/user/) - Main help system with all topics
- **Configuration**: [`:help config`](https://neovim.io/doc/user/config.html) - Configuration options and setup
- **Autocommands**: [`:help autocmd`](https://neovim.io/doc/user/autocmd.html) - Event-driven programming reference
- **User Commands**: [`:help user-commands`](https://neovim.io/doc/user/map.html#user-commands) - Custom command creation

## Best Practices and Guidelines

### Community Best Practices
- **Nvim Best Practices**: [GitHub - lumen-oss/nvim-best-practices](https://github.com/lumen-oss/nvim-best-practices) - Collection of DOs and DON'Ts for modern Neovim Lua plugin development
- **Plugin Template**: [GitHub - greggh/neovim-plugin-template](https://github.com/greggh/neovim-plugin-template) - Standardized plugin structure with best practices
- **Awesome Neovim**: [GitHub - rockerBOO/awesome-neovim](https://github.com/rockerBOO/awesome-neovim) - Curated list of plugins and development resources

### Development Guides
- **Writing Plugins in Lua**: [Miguel Crespo - How to write a neovim plugin in lua](https://miguelcrespo.co/posts/how-to-write-a-neovim-plugin-in-lua/)
- **Beginner Guide Part 1**: [Alpha2Phi - Writing Neovim Plugins](https://alpha2phi.medium.com/writing-neovim-plugins-a-beginner-guide-part-i-e169d5fd1a58)
- **Linode Tutorial**: [How to Write a Neovim Plugin with Lua](https://www.linode.com/docs/guides/write-a-neovim-plugin-with-lua/)
- **First Plugin Guide**: [DEV.to - How I developed my first Neovim plugin](https://dev.to/iamgoncaloalves/how-i-developed-my-first-neovim-plugin-a-step-by-step-guide-1lcb)

## Testing and Quality Assurance

### Testing Frameworks
- **Plenary**: [`:help plenary.test`](https://github.com/nvim-lua/plenary.nvim) - Testing framework for Neovim plugins
- **Busted**: [Olivine Labs - Busted](https://lunarmodules.github.io/busted/) - Lua testing framework compatible with Neovim

### Code Quality
- **Selene**: [GitHub - kampfkarren/selene](https://github.com/kampfkarren/selene) - Lua linter for Neovim plugins
- **Stylua**: [GitHub - JohnnyMorganz/StyLua](https://github.com/JohnnyMorganz/StyLua) - Lua code formatter

## Distribution and Packaging

### Plugin Managers
- **Packer**: [GitHub - wbthomason/packer.nvim](https://github.com/wbthomason/packer.nvim) - Plugin manager with Lua API
- **Lazy**: [GitHub - folke/lazy.nvim](https://github.com/folke/lazy.nvim) - Modern plugin manager
- **Plug**: [GitHub - junegunn/vim-plug](https://github.com/junegunn/vim-plug) - Minimalist Vim plugin manager

### Publishing
- **LuaRocks**: [LuaRocks Documentation](https://luarocks.org/) - Package manager for Lua modules
- **GitHub Releases**: Standard practice for plugin distribution
- **Neovimcraft**: [neovimcraft.com](https://neovimcraft.com/) - Plugin discovery and showcase

## Community Resources

### Forums and Discussion
- **Reddit r/neovim**: [r/neovim](https://www.reddit.com/r/neovim/) - Community discussions and support
- **Neovim Discourse**: [Neovim Discourse](https://neovim.discourse.group/) - Official community forum
- **GitHub Issues**: Check existing plugin repositories for common issues

### Learning Resources
- **Neovim for Developers**: [Poltora.dev - Complete Guide](https://poltora.dev/neovim-for-developers/)
- **Practical Neovim**: [Alpha2Phi - Learn Neovim The Practical Way](https://alpha2phi.medium.com/learn-neovim-the-practical-way-8818fcf483f)
- **VonHeikemen Devlog**: [Neovim Plugins to Get Started](https://vonheikemen.github.io/devlog/tools/neovim-plugins-to-get-started/)

## Development Workflow Rules

### Documentation Requirements
1. **README.md**: Include installation instructions, configuration examples, and feature overview
2. **Help Documentation**: Create `doc/plugin_name.txt` with Vim help format
3. **Code Comments**: Use Lua docstrings and inline comments for complex logic
4. **Changelog**: Maintain a changelog for version releases

### Code Standards
1. **Lua Style**: Follow [lua-style-guide](https://github.com/luarocks/lua-style-guide)
2. **Naming Conventions**: Use snake_case for functions, PascalCase for modules
3. **Error Handling**: Implement proper error handling with `pcall` and user feedback
4. **Performance**: Avoid expensive operations in hot paths, use async where appropriate

### Testing Standards
1. **Unit Tests**: Test individual functions and modules
2. **Integration Tests**: Test plugin functionality in Neovim environment
3. **CI/CD**: Use GitHub Actions for automated testing and linting
4. **Manual Testing**: Test across different Neovim versions and configurations

### Distribution Standards
1. **Versioning**: Use semantic versioning (MAJOR.MINOR.PATCH)
2. **Licensing**: Include appropriate open-source license (MIT recommended)
3. **Compatibility**: Specify minimum Neovim version requirements
4. **Dependencies**: Clearly document required dependencies and versions