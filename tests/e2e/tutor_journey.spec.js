import { expect, test } from "@playwright/test";

test("tutor can open studio, courses and earnings", async ({ page }) => {
  await page.goto("/auth/");
  await page.locator('input[name="username"]').fill("mrs.sen");
  await page.locator('input[name="password"]').fill("demo1234");
  await page.getByRole("button", { name: "Continue" }).click();

  await page.goto("/studio/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/studio/courses/");
  await expect(page.getByRole("heading", { name: "Your courses" })).toBeVisible();

  await page.goto("/studio/courses/new/");
  await expect(page.getByRole("heading", { name: /Create once/ })).toBeVisible();

  await page.goto("/studio/earnings/");
  await expect(page.getByRole("heading", { name: /80% of every sale/ })).toBeVisible();
});
