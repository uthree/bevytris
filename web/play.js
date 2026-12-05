const launcher = document.querySelector("#launcher");
const play = document.querySelector("#play");
const status = document.querySelector("#status");
const game = document.querySelector("#game");

play.addEventListener("click", async () => {
  play.disabled = true;
  status.textContent = "Loading…";

  try {
    if (!await navigator.gpu?.requestAdapter()) {
      status.textContent = "WebGPU is unavailable. Open this page in a WebGPU-enabled browser.";
      play.disabled = false;
      return;
    }
    const { default: start } = await import("./bevytris.js");
    await start();
    launcher.hidden = true;
    game.focus();
  } catch (error) {
    console.error(error);
    status.textContent = "The game could not start. Reload the page to try again.";
  }
});

play.disabled = false;
