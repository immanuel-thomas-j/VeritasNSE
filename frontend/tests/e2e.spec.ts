import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test.describe("ArthaDesk AI E2E & WCAG 2.2 AA Accessibility", () => {
  test("Full evaluator user journey and axe-core accessibility scan", async ({ page }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });

    await page.goto("/");
    await expect(page.getByRole("heading", { name: /ArthaDesk AI/i })).toBeVisible();

    // 1. Accessibility scan on Dashboard (WCAG 2.0/2.1/2.2 A & AA)
    const axeDash = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    expect(axeDash.violations).toEqual([]);

    // 2. Search for RELIANCE
    await page.getByLabel(/Search NSE Ticker/i).fill("RELIANCE");
    await page.getByRole("button", { name: "Search" }).click();
    await expect(page.getByText("RELIANCE.NS")).toBeVisible();

    // 3. Trigger research workflow
    await page.getByRole("button", { name: "Research" }).first().click();
    await expect(page.getByText(/Latest Forecast: RELIANCE\.NS/i)).toBeVisible({ timeout: 15000 });

    // 4. Inspect Agent Debate (9 agent cards)
    await page.getByRole("tab", { name: "Agent Debate" }).click();
    await expect(page.getByText("FundamentalAnalyst")).toBeVisible();
    await expect(page.getByText("ResearchJudge")).toBeVisible();
    await expect(page.getByText("RiskManager")).toBeVisible();

    // 5. Inspect Evidence Explorer
    await page.getByRole("tab", { name: "Evidence Explorer" }).click();
    await expect(page.getByText(/Passage ID:/i).first()).toBeVisible();

    // 6. Inspect Forecasts & Calibration
    await page.getByRole("tab", { name: "Forecasts & Calibration" }).click();
    await expect(page.getByText(/Brier Score:/i)).toBeVisible();

    // 7. Paper Portfolio & Risk Analytics
    await page.getByRole("tab", { name: "Paper Portfolio" }).click();
    await page.getByRole("button", { name: /Submit Paper Order/i }).click();
    await page.getByRole("tab", { name: "Risk Analytics" }).click();
    await expect(page.getByText(/Deterministic Stress Tests/i)).toBeVisible();

    // 8. Market Shock Lab
    await page.getByRole("tab", { name: "Market Shock" }).click();
    await page.getByRole("button", { name: /Inject Market Shock & Compare/i }).click();
    await expect(page.getByText(/Before:/i).first()).toBeVisible({ timeout: 15000 });

    // 9. Data-Source Status
    await page.getByRole("tab", { name: "Data-Source Status" }).click();
    await expect(page.getByText(/NSE \/ BSE Corporate Filings Adapter/i)).toBeVisible();

    expect(consoleErrors).toEqual([]);
  });
});
