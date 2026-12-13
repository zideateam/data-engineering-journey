# Module 6 Reporting CLI

## Run from a fresh clone

```bash
git clone <your-repository-url> data-engineering-journey
cd data-engineering-journey
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 week-06/report.py
```

The default command reads the configured sales CSV and prints the top five
items by revenue. The source, ranking metric, grouping, and row limit can be
changed with CLI flags.

## Precedence checks

The settings are applied in this order:

```text
built-in defaults < config.yaml < environment variables < command-line flags
```

Run these commands from the repository root with the virtual environment
active:

### 1. Command-line value

```bash
python3 week-06/report.py --top 2 --log-level DEBUG
```

Relevant output:

```text
DEBUG    setting top    = 2 (command line)
```

### 2. Environment value

```bash
REPORT_TOP=3 python3 week-06/report.py --log-level DEBUG
```

Relevant output:

```text
DEBUG    setting top    = 3 (env (REPORT_TOP))
```

### 3. Command line overrides the environment

```bash
REPORT_TOP=3 python3 week-06/report.py --top 2 --log-level DEBUG
```

Relevant output:

```text
DEBUG    setting top    = 2 (command line)
```

The debug output also shows the origin of `source`, `by`, and `group`, and
prints the API key only in masked form.

## Reflection

I nearly hard-coded `top = 5` and the CSV source path directly in the report
logic because those were the values I used most often while testing. I stopped
when I realized that changing a report for another dataset would then require
editing Python code, so I kept the values configurable and made the precedence
explicit.
