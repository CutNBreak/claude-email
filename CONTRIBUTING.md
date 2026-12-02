# Contributing to Claude Email

Thank you for your interest in contributing to Claude Email!

## Reporting Bugs

Please use [GitHub Issues](https://github.com/CutNBreak/claude-email/issues) to report bugs. Include:

- Steps to reproduce the issue
- Expected vs actual behavior
- Claude Code version and OS
- Relevant error messages or output

## Suggesting Features

Open a [GitHub Issue](https://github.com/CutNBreak/claude-email/issues) for feature suggestions and questions.

## Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Test: `uv run --with pytest --with dnspython pytest`, `uvx ruff check . && uvx ruff format --check .`,
   and `claude plugin validate .`; then load it with `claude --plugin-dir .` and try the skill you changed
5. Commit with a clear message (`git commit -m "feat: add your feature"`)
6. Push to your fork (`git push origin feature/your-feature`)
7. Open a Pull Request against `main`

## Code Style

- **SKILL.md files**: Follow the [Agent Skills open standard](https://agentskills.io) with YAML frontmatter
- **Python scripts**: Python 3.11+, standard library where possible, a PEP 723 header listing any
  dependency, a docstring, an argparse CLI with `--json`, and tests in `tests/`
- **Hooks**: read the event JSON from stdin, never fail on bad input, and act only on email-shaped input
- **Naming**: short kebab-case skill directories under `skills/` (`audit` is `/email:audit` in the plugin)
- **Paths**: reach shared files through `${CLAUDE_SKILL_DIR}/../email/...` so plugin and standalone installs both work
- **Size limits**: Keep SKILL.md files under 500 lines, reference files under 200 lines

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation changes
- `refactor:` code restructuring

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
