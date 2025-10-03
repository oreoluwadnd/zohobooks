
## General Instruction Applied to All Prompts

**Core Directive:** "Don't write any code until I tell you to do so."

**Why this mattered:** This instruction ensured the LLM would first analyze problems, explain solutions, and wait for confirmation before implementing changes. It prevented premature solutions and allowed for collaborative problem-solving, making the development process more thoughtful and deliberate.

---

## 1. Project Structure Setup
**Prompt:** "Set up a production-grade Python web scraping project structure using Poetry for dependency management. Include proper logging, configuration, and modular design for scraping Zoho Books invoices."

**How it helped:** Established a professional project architecture with proper separation of concerns (browser management, scraping logic, CSV export, logging), making the code maintainable and scalable from day one.

---

## 2. Playwright Migration Strategy  
**Prompt:** "The element handles are becoming stale/detached when converting from locators. Explain what's wrong with the current approach and how to fix it by using Playwright's modern locator API throughout."

**How it helped:** Identified the root cause of the scraping failure (stale element handles) and provided a clear migration path from element handles to locators. This was crucial for making the scraper actually work with dynamic web pages.

---

## 3. Debugging Extraction Logic
**Prompt:** "Looking at the logs, 27 rows were found but 0 invoices extracted. Don't write code yet, just tell me what is wrong."

**How it helped:** Through analysis of logs and HTML structure, the LLM identified that:
- The extraction was working
- The status filter was excluding all results
- Status values needed case-insensitive comparison
This diagnosis saved hours of trial-and-error debugging.

---

## 4. HTML Structure Analysis
**Prompt:** *[Provided actual HTML of a table row]* "What is this?"

**How it helped:** By analyzing the real HTML structure from the page, the LLM confirmed:
- The expected column structure was correct
- All data fields were present in the HTML
- The issue was in filtering logic, not extraction
This concrete analysis prevented unnecessary refactoring of working code.


## 5. User Experience Enhancement
**Prompt:** "Log the result in nice table form in the terminal when done"

**How it helped:** Added visual feedback showing scraped results in a formatted table, making it easy to verify success at a glance without opening CSV files. Improved the demo-ability of the project for technical interviews.

---

## Key Takeaway

The "don't write code until I say so" instruction was transformative. It shifted the LLM from being a code generator to a collaborative debugging partner. This approach:
- Prevented wasted effort on wrong solutions
- Enabled deeper understanding of problems before fixing them
- Made the development process more iterative and thoughtful
- Resulted in better architectural decisions