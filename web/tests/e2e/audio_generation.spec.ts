import { test, expect } from '@playwright/test';

test('audio generation UI flow from text input to WAV download', async ({ page }) => {
  await page.goto('/');

  // Let Astro's client:load hydrate the React component
  await page.waitForTimeout(1000);

  // 1. Enter text
  const textarea = page.locator('textarea');
  await expect(textarea).toBeVisible();
  await textarea.fill(''); // Clear first to ensure React state sync
  await textarea.fill('こんにちは、今日はいい天気ですね。\n音声テストをしています。');

  // Wait for React state to update based on the text inputs by checking if the button enables

  // 2. Click generate button
  const generateBtn = page.locator('button', { hasText: '音声を生成' });
  await expect(generateBtn).toBeEnabled({ timeout: 5000 });
  await generateBtn.click();

  // 3. Wait for generation to finish (progress bar completes) via the real backend API!
  // The UI will show the "確認してダウンロード" button.
  // Real API takes a few seconds on GPU but potentially minutes on CPU so increase timeout vastly.
  const verifyDownloadBtn = page.locator('button', { hasText: '確認してダウンロード' });
  await verifyDownloadBtn.waitFor({ state: 'visible', timeout: 120000 });
  await verifyDownloadBtn.click();

  // 4. Captcha modal appears. Click "私はロボットではありません"
  const captchaCheck = page.getByText('私はロボットではありません');
  await captchaCheck.waitFor({ state: 'visible' });
  await captchaCheck.click();

  // 5. Verify the generated output button changes its label confirming successful flow completion
  // This verifies that the 1.2s delay + 300ms verification correctly unlocked the fake-anchor download trigger!
  const successBtn = page.locator('button', { hasText: 'WAVをダウンロード' });
  await expect(successBtn).toBeVisible({ timeout: 15000 });
});
