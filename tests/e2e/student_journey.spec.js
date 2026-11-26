import { expect, test } from "@playwright/test";

test("student can land, sign in and open the classroom screens", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: /Every mistake/ })).toBeVisible();

  await page.goto("/auth/");
  await page.locator('input[name="username"]').fill("riya");
  await page.locator('input[name="password"]').fill("demo1234");
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page).toHaveURL(/\/home\/$/);

  await page.locator('a[href="/upload/"]').first().click();
  await expect(page).toHaveURL(/\/upload\/$/);
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/revise/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/market/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/settings/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
});
