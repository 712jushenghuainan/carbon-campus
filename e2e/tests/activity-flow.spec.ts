import { expect, test } from "@playwright/test";

test("login, check in, and see the new activity in the student record", async ({ page }) => {
  await page.goto("/");
  const flow = await page.evaluate(async () => {
    const studentId = `PW${Date.now()}${Math.floor(Math.random() * 1000)}`.slice(0, 20);
    const password = "Playwright123!";
    const registerResponse = await fetch("/api/v1/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: studentId, username: "浏览器测试", password }),
    });
    if (!registerResponse.ok) throw new Error(`register failed: ${registerResponse.status}`);

    const loginResponse = await fetch("/api/v1/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: studentId, password }),
    });
    if (!loginResponse.ok) throw new Error(`login failed: ${loginResponse.status}`);
    const login = await loginResponse.json();
    const headers = {
      "Content-Type": "application/json",
      Authorization: `Bearer ${login.access_token}`,
    };

    const factorsResponse = await fetch("/api/v1/factors");
    const factors = await factorsResponse.json();
    if (!factors.data?.length) throw new Error("no active factor is seeded");
    const factor = factors.data[0];
    const submitResponse = await fetch("/api/v1/activities", {
      method: "POST",
      headers,
      body: JSON.stringify({ factor_id: factor.id, amount: "1", image_path: "playwright-proof.jpg" }),
    });
    if (!submitResponse.ok) throw new Error(`activity submit failed: ${submitResponse.status}`);
    const submitted = await submitResponse.json();

    const recordsResponse = await fetch("/api/v1/activities/my", { headers });
    if (!recordsResponse.ok) throw new Error(`activity list failed: ${recordsResponse.status}`);
    const records = await recordsResponse.json();
    return {
      role: login.role,
      activityId: submitted.data.activity_id,
      row: records.data.find((item: { id: number }) => item.id === submitted.data.activity_id),
    };
  });

  expect(flow.role).toBe("student");
  expect(flow.activityId).toBeTruthy();
  expect(flow.row).toMatchObject({ status: "pending", factorName: expect.any(String) });
});
