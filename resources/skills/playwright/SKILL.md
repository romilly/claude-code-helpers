---
name: playwright
description: Playwright Python locator patterns and testing reference. Use when writing or fixing Playwright tests.
---

# Playwright Python Quick Reference

## Locators (preferred order)

Use semantic locators over CSS selectors:

```python
# By role (preferred)
page.get_by_role("link", name="Scan")
page.get_by_role("button", name="Submit")
page.get_by_role("heading", name="Title")

# By text
page.get_by_text("Hello world")

# By label (form fields)
page.get_by_label("Username")

# By placeholder
page.get_by_placeholder("Search...")

# By test id
page.get_by_test_id("submit-button")

# CSS selector (last resort)
page.locator("div.my-class")
```

## Chaining locators (scoping to a parent)

```python
# Find element inside a parent
page.locator("nav").get_by_role("link", name="Scan")
page.locator("table").get_by_text("192.168.1.1")

# Filter
page.get_by_role("listitem").filter(has_text="Product")
```

**Do NOT use `>>` syntax** — it is not standard Playwright Python API.

## Actions

```python
page.goto("http://localhost:8000")
locator.click()
locator.fill("text")
locator.check()           # checkbox
locator.select_option("value")
```

## Assertions

```python
from playwright.sync_api import expect

expect(locator).to_be_visible()
expect(locator).to_contain_text("expected")
expect(locator).to_have_count(3)
expect(locator).to_have_attribute("href", "/path")
expect(page).to_have_url("http://...")
expect(page).to_have_title("Page Title")
```

## Common patterns

```python
# Wait for element after htmx/AJAX
expect(page.locator("#result")).to_contain_text("done")

# Table rows
rows = page.locator("table tbody tr")
expect(rows).to_have_count(5)

# Click link in nav, check result
page.locator("nav").get_by_role("link", name="Devices").click()
expect(page.locator("table")).to_be_visible()
```

## Pytest fixtures

```python
# conftest.py provides page fixture automatically with pytest-playwright
def test_example(page: Page) -> None:
    page.goto(server_url)
```
