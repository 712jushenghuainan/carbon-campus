import { randomUUID } from "node:crypto";
import { expect, test } from "@playwright/test";

// Matches feature/frontend-base at 2b5bb6543f065cde4e8593c00e3ba56d9ff37e69.
// API calls create fixtures only. Login, check-in and record verification use Vue controls.
for (const amount of [1, 2.5, 0.25]) {
  test(`real Vue login, check-in ${amount}, and record visibility`, async ({ page, request }, testInfo) => {
    const studentId = `UI${randomUUID().replaceAll("-", "").slice(0, 16)}`;
    const password = "UiFixture123!";
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("console", (message) => {
      if (message.type() === "error") errors.push(message.text());
    });

    const registration = await request.post("/api/v1/auth/register", {
      data: { student_id: studentId, username: "UI测试学生", password },
    });
    expect(registration.status(), "Create a fresh student fixture").toBe(200);

    try {
      await page.goto("/login");
      await page.getByPlaceholder("请输入学号").fill(studentId);
      await page.getByPlaceholder("请输入密码").fill(password);
      await page.getByRole("button", { name: "登录", exact: true }).click();
      await expect(page).toHaveURL(/\/home$/);
      await expect(page.locator(".user-info")).toContainText(studentId);

      await page.getByRole("menuitem", { name: "低碳打卡", exact: true }).click();
      await expect(page.getByRole("heading", { name: "低碳打卡", exact: true })).toBeVisible();
      await page.getByText("请选择行为类型", { exact: true }).click();
      await page.getByRole("option").first().click();
      await page.getByRole("spinbutton").fill(String(amount));
      await page.getByPlaceholder("如 demo/evidence.jpg").fill(`e2e/${studentId}.jpg`);

      const submitted = page.waitForResponse((response) =>
        response.url().endsWith("/api/v1/activities") && response.request().method() === "POST",
      );
      await page.getByRole("button", { name: "提交打卡", exact: true }).click();
      const response = await submitted;
      expect(response.status(), "Vue submits the check-in").toBe(200);
      const body = await response.json();
      const activityId = body.data.activity_id;
      expect(activityId).toBeGreaterThan(0);
      await expect(page.getByText(`打卡编号：${activityId}`, { exact: true })).toBeVisible();
      await expect(page.getByText("待审核", { exact: true })).toBeVisible();

      await page.getByRole("menuitem", { name: "打卡记录", exact: true }).click();
      await expect(page.getByRole("heading", { name: "打卡记录", exact: true })).toBeVisible();
      const row = page.getByRole("row").filter({
        has: page.getByRole("cell", { name: String(activityId), exact: true }),
      });
      await expect(row).toHaveCount(1);
      await expect(row.getByText("待审核", { exact: true })).toBeVisible();
      await expect(row.getByRole("cell").nth(2)).toHaveText(String(amount));
      await page.reload();
      await expect(row).toBeVisible();
      await testInfo.attach("record-page", {
        body: await page.screenshot({ fullPage: true }),
        contentType: "image/png",
      });
      expect(errors, "No browser console or uncaught errors").toEqual([]);
    } finally {
      await testInfo.attach("console-errors", {
        body: JSON.stringify(errors, null, 2),
        contentType: "application/json",
      });
    }
  });
}
