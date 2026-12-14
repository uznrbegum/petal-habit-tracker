const authForm = document.getElementById("auth-form");
const registering = authForm.dataset.mode === "register";

if (PetalsAPI.getTokens()?.access) window.location.replace("/");

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = authForm.querySelector("button[type=submit]");
  const message = document.getElementById("auth-error");
  const values = Object.fromEntries(new FormData(authForm));
  button.disabled = true;
  button.textContent = registering ? "Creating your account…" : "Logging in…";
  message.textContent = "";

  try {
    if (registering) {
      const result = await PetalsAPI.register(values);
      PetalsAPI.saveTokens({ access: result.access, refresh: result.refresh });
    } else {
      PetalsAPI.saveTokens(await PetalsAPI.login(values));
    }
    window.location.replace("/");
  } catch (error) {
    message.textContent = error.message;
    button.disabled = false;
    button.textContent = registering ? "Create account" : "Log in";
  }
});
