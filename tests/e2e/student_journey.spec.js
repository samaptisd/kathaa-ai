import { expect, test } from "@playwright/test";

test("student can land, sign in and open the classroom screens", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: /Every mistake/ })).toBeVisible();
  await expect(page.locator(".neuron-bg")).toBeAttached();
  await expect(page.locator(".voice-bg")).toBeAttached();
  await expect(page.locator(".voice-waveform span")).toHaveCount(20);
  const slider = page.locator("[data-slider]");
  await expect(slider).toBeVisible();
  await expect(slider.locator(".slider-dot")).toHaveCount(5);
  await expect(slider.locator("[data-slide].active")).toHaveAttribute("data-slide", "0");
  await expect(slider.locator("[data-slide].active")).toHaveAttribute("data-slide", "1", { timeout: 7000 });
  const box = await slider.boundingBox();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2 - 90, { steps: 6 });
  await page.mouse.up();
  await expect(slider.locator("[data-slide].active")).toHaveAttribute("data-slide", "2");

  await page.goto("/auth/");
  await page.locator('input[name="username"]').fill("riya");
  await page.locator('input[name="password"]').fill("demo1234");
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page).toHaveURL(/\/home\/$/);
  await expect(page.getByRole("heading", { name: /Namaste/ })).toBeVisible();
  await expect(page.getByText("TODAY'S FOCUS")).toBeVisible();
  await expect(page.getByRole("heading", { name: "My chapters" })).toBeVisible();

  await page.locator('a[href="/upload/"]').first().click();
  await expect(page).toHaveURL(/\/upload\/$/);
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/revise/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/market/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: /View course/ }).first()).toBeVisible();
  await page.getByRole("link", { name: /View course/ }).first().click();
  await expect(page).toHaveURL(/\/market\/\d+\/$/);
  await expect(page.getByText("Pay with UPI")).toBeVisible();
  await expect(page.getByRole("button", { name: /and unlock/ })).toBeVisible();

  await page.goto("/settings/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await page.getByRole("button", { name: "Sign out" }).first().click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByRole("link", { name: "Sign in" }).first()).toBeVisible();
});
