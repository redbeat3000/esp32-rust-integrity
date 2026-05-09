const puppeteer = require('puppeteer-core');
const fs = require('fs');

(async () => {
  const url = process.argv[2];
  const output = process.argv[3];
  
  if (!url || !output) {
    console.error("Usage: node screenshot.js <url> <output.png>");
    process.exit(1);
  }

  const executablePath = process.env.PUPPETEER_EXECUTABLE_PATH || '/usr/bin/google-chrome';

  console.log(`Launching browser with ${executablePath}...`);
  const browser = await puppeteer.launch({
    executablePath,
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 800 });

  console.log(`Navigating to ${url}...`);
  await page.goto(url, { waitUntil: 'networkidle2' });

  // Wait a little bit for the UI to fully render
  await new Promise(r => setTimeout(r, 2000));
  
  // Try to click play if there's a play button (Wokwi might auto-play or need a click)
  try {
    // Attempt to find and click the play button or canvas
    const playButton = await page.$('.play-button, button:contains("Play")');
    if (playButton) {
      await playButton.click();
      console.log("Clicked play button.");
    } else {
        // Just click in the middle of the screen to focus
        await page.mouse.click(640, 400);
    }
  } catch (e) {
    console.log("No obvious play button found or error clicking:", e.message);
  }

  // Wait for simulation to run and log output to appear
  console.log("Waiting for simulation to run...");
  await new Promise(r => setTimeout(r, 5000));

  console.log(`Saving screenshot to ${output}...`);
  await page.screenshot({ path: output });

  await browser.close();
  console.log("Done.");
})();
