import { expect, test } from "@playwright/test";

test("new student can create an account", async ({ page }) => {
  const identifier = `playwright-${Date.now()}@example.com`;
  await page.goto("/auth/?mode=signup");
  await expect(page.locator(".auth-card")).toBeVisible();
  await expect(page.locator(".auth-showcase")).toBeVisible();
  await expect(page.getByText("Kathaa says:")).toBeVisible();
  await page.locator('select[name="role"]').selectOption("student");
  await page.locator('input[name="identifier"]').fill(identifier);
  await page.locator('input[name="password"]').fill("secret123");
  await page.locator('input[name="class_level"]').fill("5");
  await page.locator('select[name="voice_language"]').selectOption("bn");
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page).toHaveURL(/\/home\/$/);
});
