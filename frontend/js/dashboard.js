const habitList = document.getElementById("habit-list");
const habitTemplate = document.getElementById("habit-template");
const habitDialog = document.getElementById("habit-dialog");
const habitForm = document.getElementById("habit-form");
const settingsDialog = document.getElementById("settings-dialog");
const toast = document.getElementById("toast");
let habits = [];
let toastTimer;
const iconPaths = {
  water: '<path d="M12 3.5S5.5 11 5.5 15.2a6.5 6.5 0 0 0 13 0C18.5 11 12 3.5 12 3.5Z"/><path d="M9 16a3 3 0 0 0 3 3"/>',
  read: '<path d="M12 6.5c-2.3-2-5.2-2.7-8.5-2v13c3.3-.7 6.2 0 8.5 2 2.3-2 5.2-2.7 8.5-2v-13c-3.3-.7-6.2 0-8.5 2Z"/><path d="M12 6.5v13"/>',
  skin: '<path d="M8 5h8l1 3v11H7V8l1-3Z"/><path d="M9 5V3.5h6V5m-5 7h4m-2-2v4"/>',
  move: '<circle cx="12" cy="12" r="8.5"/><path d="m8.5 13 2.2-2.2 2.1 2.1 3.1-3.1M13 9.8h2.9v2.9"/>',
  journal: '<path d="M6 4.5h12v15H6zM9 8h6m-6 3.5h6m-6 3.5h3"/><path d="M4 7v10"/>',
  sleep: '<path d="M16.8 15.4A8.1 8.1 0 0 1 8.6 7.2a8 8 0 1 0 8.2 8.2Z"/><path d="m17.5 4 .5 1.5 1.5.5-1.5.5-.5 1.5L17 6.5 15.5 6l1.5-.5.5-1.5Z"/>',
};

function localDate(date = new Date()) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}
function showToast(message) {
  toast.textContent = message;
  toast.classList.add("visible");
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove("visible"), 2000);
}
function showError(message = "") {
  const banner = document.getElementById("app-error");
  banner.textContent = message;
  banner.hidden = !message;
}

function renderHabits() {
  habitList.replaceChildren();
  habits.forEach((habit) => {
    const fragment = habitTemplate.content.cloneNode(true);
    const card = fragment.querySelector(".habit-card");
    const mainButton = card.querySelector(".habit-main");
    const icon = card.querySelector(".habit-icon");
    const iconName = (habit.icon || "water").toLowerCase();
    card.dataset.id = habit.id;
    mainButton.setAttribute("aria-pressed", String(habit.today_completed));
    mainButton.setAttribute("aria-label", `${habit.today_completed ? "Mark incomplete" : "Mark complete"}: ${habit.title}`);
    card.querySelector(".habit-copy strong").textContent = habit.title;
    card.querySelector(".habit-copy small").textContent = habit.description || habit.category || "A little time for yourself";
    icon.classList.add(`icon-${iconName.replace(/[^a-z0-9_-]/g, "")}`);
    icon.querySelector("svg").innerHTML = iconPaths[iconName] || iconPaths.water;
    if (habit.today_completed) card.classList.add("completed");
    habitList.append(fragment);
  });
  document.getElementById("habit-count").textContent = habits.length;
}

function renderWeekly(data) {
  const chart = document.getElementById("chart-bars");
  chart.replaceChildren();
  data.weekly_progress.forEach((day) => {
    const column = document.createElement("div");
    column.className = "day-column";
    const percent = document.createElement("span");
    percent.className = "day-percent";
    percent.textContent = `${day.percentage}%`;
    const bar = document.createElement("span");
    bar.className = `day-bar${day.date === data.date ? " today-bar" : ""}`;
    bar.style.setProperty("--bar", `${Math.max(day.percentage, 3)}%`);
    bar.title = `${day.label}: ${day.percentage}% (${day.completed}/${day.total})`;
    const label = document.createElement("span");
    label.className = `day-label${day.date === data.date ? " today-label" : ""}`;
    label.textContent = day.short_label;
    column.append(percent, bar, label);
    chart.append(column);
  });
  document.getElementById("weekly-percent").innerHTML = `${data.weekly_average_percentage}<span>%</span>`;
  document.getElementById("week-range").textContent = data.week_range;
  document.getElementById("weekly-checkins").textContent = `${data.weekly_completed} habit check-ins this week`;
  document.getElementById("weekly-chart").setAttribute("aria-label", `Weekly progress: ${data.weekly_progress.map((day) => `${day.label} ${day.percentage}%`).join(", ")}`);
}
function renderDashboard(data) {
  habits = data.habits;
  const percent = data.daily_completion_percentage;
  document.getElementById("completed-count").textContent = data.completed_habits;
  document.getElementById("total-count").textContent = data.total_active_habits;
  document.getElementById("completion-percent").textContent = percent;
  document.getElementById("ring-percent").innerHTML = `${percent}<span>%</span>`;
  document.getElementById("progress-ring").style.background = `conic-gradient(var(--sage) 0 ${percent}%, #E6DDC8 ${percent}% 100%)`;
  document.getElementById("progress-ring").setAttribute("aria-label", `Daily completion: ${percent} percent`);
  document.getElementById("linear-progress").style.width = `${percent}%`;
  const motivation = document.getElementById("motivation-title");
  if (percent === 100) motivation.innerHTML = "You showed up<br>for yourself today.";
  else if (data.completed_habits > 0) motivation.innerHTML = "You’re making<br>lovely progress.";
  else motivation.innerHTML = "A little progress<br>goes a long way.";
  renderHabits();
  renderWeekly(data);
}
async function refreshDashboard() {
  showError("");
  renderDashboard(await PetalsAPI.dashboard(localDate()));
}
async function loadDashboard() {
  if (!PetalsAPI.getTokens()?.access) { window.location.replace("/login.html"); return; }
  try {
    const user = await PetalsAPI.me();
    document.getElementById("user-name").textContent = user.username;
    document.getElementById("user-avatar").textContent = user.username.charAt(0).toUpperCase();
    document.getElementById("settings-username").textContent = user.username;
    document.getElementById("settings-email").textContent = user.email || "Not provided";
    document.getElementById("current-date").textContent = new Intl.DateTimeFormat(undefined, { weekday: "long", month: "long", day: "numeric", year: "numeric" }).format(new Date()).toUpperCase();
    await refreshDashboard();
  } catch (error) {
    showError(error.message);
    if (!PetalsAPI.getTokens()) window.location.replace("/login.html");
  }
}
function openHabitDialog(habit = null) {
  window.editingHabit = habit;
  habitForm.reset();
  document.getElementById("habit-form-error").textContent = "";
  document.getElementById("habit-dialog-title").textContent = habit ? "Edit habit" : "Add a habit";
  if (habit) {
    habitForm.elements.title.value = habit.title;
    habitForm.elements.description.value = habit.description;
    habitForm.elements.category.value = habit.category;
  }
  habitDialog.showModal();
}
document.getElementById("add-habit-button").addEventListener("click", () => openHabitDialog());
document.querySelector(".modal-close").addEventListener("click", () => habitDialog.close());
document.querySelector(".cancel-button").addEventListener("click", () => habitDialog.close());
habitForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(habitForm));
  const icons = { wellness: "water", learning: "read", "self-care": "skin", movement: "move", mindfulness: "journal", rest: "sleep" };
  const payload = { ...data, icon: icons[data.category] || "water" };
  try {
    if (window.editingHabit) await PetalsAPI.updateHabit(window.editingHabit.id, payload);
    else await PetalsAPI.createHabit(payload);
    habitDialog.close();
    await refreshDashboard();
    showToast(window.editingHabit ? "Habit updated." : "Habit added. Nice and steady.");
  } catch (error) { document.getElementById("habit-form-error").textContent = error.message; }
});
habitList.addEventListener("click", async (event) => {
  const card = event.target.closest(".habit-card");
  if (!card) return;
  const habit = habits.find((item) => String(item.id) === card.dataset.id);
  if (!habit) return;
  if (event.target.closest(".edit-habit")) return openHabitDialog(habit);
  if (event.target.closest(".delete-habit")) {
    if (!window.confirm(`Delete “${habit.title}”? Its completion history will also be removed.`)) return;
    try { await PetalsAPI.deleteHabit(habit.id); await refreshDashboard(); showToast("Habit deleted."); }
    catch (error) { showError(error.message); }
    return;
  }
  if (!event.target.closest(".habit-main")) return;
  try {
    if (habit.today_completion_id && habit.today_completed) await PetalsAPI.deleteCompletion(habit.today_completion_id);
    else if (habit.today_completion_id) await PetalsAPI.updateCompletion(habit.today_completion_id, { completed: true });
    else await PetalsAPI.createCompletion({ habit: habit.id, completion_date: localDate(), completed: true });
    await refreshDashboard();
  } catch (error) { showError(error.message); }
});
document.getElementById("logout-button").addEventListener("click", async () => {
  const tokens = PetalsAPI.getTokens();
  try { if (tokens?.refresh) await PetalsAPI.request("/api/auth/logout/", { method: "POST", body: JSON.stringify({ refresh: tokens.refresh }) }, false); }
  catch { /* Clear local credentials if the server cannot revoke the token. */ }
  PetalsAPI.clearTokens();
  window.location.replace("/login.html");
});
document.querySelectorAll(".nav-link").forEach((link) => link.addEventListener("click", (event) => {
  const href = link.getAttribute("href");
  if (href === "#settings") { event.preventDefault(); settingsDialog.showModal(); return; }
  if (!href?.startsWith("#")) return;
  event.preventDefault();
  document.querySelector(href)?.scrollIntoView({ behavior: "smooth", block: "start" });
  document.querySelectorAll(".nav-link").forEach((item) => {
    const current = item.getAttribute("href") === href;
    item.classList.toggle("active", current);
    if (current) item.setAttribute("aria-current", "page"); else item.removeAttribute("aria-current");
  });
}));
document.querySelector(".settings-close").addEventListener("click", () => settingsDialog.close());
document.querySelector(".settings-done").addEventListener("click", () => settingsDialog.close());
loadDashboard();
