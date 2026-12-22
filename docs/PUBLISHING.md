# Publish and maintain Smart Data Cleaner

## 1. Check the project locally (Windows)

1. Unzip the delivered archive. Open PowerShell in the extracted `smart-data-cleaner` folder (where README.md and pyproject.toml live).
2. Install Python 3.10+ from https://www.python.org/downloads/ if needed.
3. Run the commands below. The virtual environment isolates project dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[excel]"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m smart_data_cleaner clean examples/messy_customers.csv cleaned.csv --deduplicate --missing-token NA --fill-missing Unknown --report report.json
```

Review the source code, sample report, and LICENSE owner name; adjust the copyright attribution if needed. Do not claim code was written unaided if asked; describe AI assistance honestly.

## 2. Publish to GitHub

Create a free account or sign in at https://github.com. Create an **empty public repository** at https://github.com/new named `smart-data-cleaner`. Use description: "Local Python CSV and Excel cleaning toolkit with transparent quality reports." Do not initialize another README, license or gitignore because this project already includes them.

Install Git from https://git-scm.com/downloads if needed. In PowerShell at the extracted project root:

```powershell
git init
git add .
git commit -m "Initial release of Smart Data Cleaner"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/smart-data-cleaner.git
git push -u origin main
```

Replace YOUR-USERNAME with your actual username. If Git asks for an identity, set your preferred name and GitHub-provided no-reply email with `git config user.name "Your Name"` and `git config user.email "YOUR-NOREPLY-EMAIL"`. Authenticate through Git Credential Manager or your normal GitHub sign-in; never share a password/token.

Alternatively, use GitHub Desktop to add the existing extracted local folder as a repository and publish it publicly. Ensure the hidden .github and .gitignore files are included.

On the GitHub repository page, confirm README, LICENSE, src, tests, examples and .github/workflows/ci.yml. Open Actions to verify tests run. Enable Issues and private vulnerability reporting if available. Add relevant topics: python, data-cleaning, csv, excel, data-quality.

## 3. First release and optional package publication

After CI passes, create a GitHub release with tag `v0.1.0` and the changelog. Before publishing to PyPI, verify that the distribution name is available and does not conflict with existing packages. If needed, rename the distribution in pyproject.toml (the Python import and CLI can stay the same).

Build a wheel and source archive in a virtual environment:

```sh
python -m pip install build twine
python -m build
python -m twine check dist/*
```

Use TestPyPI first, then configure PyPI trusted publishing or follow its official upload instructions: https://packaging.python.org/en/latest/tutorials/packaging-projects/. Do not commit credentials. Publishing to PyPI is optional.

## 4. Build genuine adoption

- Week 1: test the toolkit on synthetic or public, appropriately licensed datasets; improve documentation based on real use.
- Weeks 2–4: show a real before/after demo with a small dataset to data-science classmates and colleagues. Ask what cleaning pain points are missing and invite concrete bug reports.
- Months 2–3: fix reported issues, release tested improvements, label useful beginner-friendly issues, and review external PRs fairly.
- In parallel, use other open-source projects and contribute meaningful bug fixes or documentation based on actual needs. Respect each project's contribution standards.
- Track actual users, citations, dependent projects, release downloads, independent contributors, merged PRs, and testimonials that you have permission to share. Do not buy stars, generate fake PRs, use alternate accounts, or manufacture downloads.

No adoption or contribution metric is guaranteed.
