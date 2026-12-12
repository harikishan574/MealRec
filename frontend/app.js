const $ = (id) => document.getElementById(id);
const INR_FORMATTER = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});
let authMode = "login";
let currentAccount = null;
let guestMode = false;
let currentMeals = [];

const ORDERING_PLATFORMS = [
  { id: "swiggy", name: "Swiggy", mark: "S", url: "https://www.swiggy.com/" },
  { id: "zomato", name: "zomato", mark: "Z", url: "https://www.zomato.com/" },
  { id: "blinkit", name: "blinkit", mark: "b", url: "https://blinkit.com/" },
  { id: "bigbasket", name: "bigbasket", mark: "bb", url: "https://www.bigbasket.com/" },
  { id: "zepto", name: "zepto", mark: "Z", url: "https://www.zepto.com/" },
];

async function loadAllergens() {
  const response = await fetch("/api/allergens");
  const data = await response.json();
  $("allergies").innerHTML = data.allergens
    .map((allergy) => `<label class="chip"><input type="checkbox" value="${allergy}" />${allergy}</label>`)
    .join("");
}

function setAuthMode(mode) {
  authMode = mode;
  const registering = mode === "register";
  $("auth-title").textContent = registering ? "Create your account" : "Welcome to MealRec";
  $("auth-description").textContent = registering
    ? "Create an account to save your meal profile. Use at least 12 characters for your password."
    : "Log in to continue to your saved profile, or use MealRec as a guest.";
  $("auth-submit").textContent = registering ? "Create account" : "Log in";
  $("auth-toggle").textContent = registering
    ? "Already have an account? Log in"
    : "Create an account";
  $("auth-password").autocomplete = registering ? "new-password" : "current-password";
  $("auth-error").hidden = true;
}

function showLogin() {
  $("health-warning").hidden = false;
  $("login-screen").hidden = false;
  $("profile-screen").hidden = true;
  $("plan-screen").hidden = true;
  $("meal-detail-screen").hidden = true;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function showProfile() {
  $("health-warning").hidden = true;
  $("login-screen").hidden = true;
  $("profile-screen").hidden = false;
  $("plan-screen").hidden = true;
  $("meal-detail-screen").hidden = true;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function showMealDetails(index) {
  const meal = currentMeals[index];
  if (!meal) {
    console.error("The selected meal details are unavailable.");
    return;
  }

  $("meal-detail-title").textContent = meal.name;
  $("meal-detail-context").textContent = `Day ${meal.day} · ${meal.slot.replace("-", " ")} · ${meal.cuisine}`;

  const image = $("meal-detail-image");
  image.src = meal.image;
  image.alt = `Illustrative photo of ${meal.name}`;

  const photoCredit = $("meal-photo-credit");
  photoCredit.href = meal.image_source;
  photoCredit.textContent = `Photo: ${meal.image_credit}`;
  const photoLicense = $("meal-photo-license");
  photoLicense.href = meal.image_license_url;
  photoLicense.textContent = meal.image_license;

  const meta = $("meal-detail-meta");
  meta.replaceChildren(
    ...[
      `${meal.minutes} min`,
      `${meal.calories} kcal`,
      `${meal.protein}g protein`,
      INR_FORMATTER.format(meal.budget_inr),
    ].map((text) => {
      const item = document.createElement("span");
      item.textContent = text;
      return item;
    }),
  );

  fillRecipeList($("meal-ingredients"), meal.ingredients, "Ingredient details are unavailable.");
  fillRecipeList($("meal-instructions"), meal.instructions, "Cooking steps are unavailable.");
  const allergens = Array.isArray(meal.allergens) ? meal.allergens : null;
  $("meal-allergen-note").textContent = allergens === null
    ? "Allergen details are unavailable for this meal; check ingredient labels."
    : allergens.length
      ? `Catalog allergen flags: ${allergens.join(", ")}. Check ingredient labels and avoid cross-contact.`
      : "No allergens are flagged in the catalog; check ingredient labels.";

  $("online-store-links").replaceChildren(
    ...ORDERING_PLATFORMS.map((platform) => {
      const link = document.createElement("a");
      link.className = `online-store online-store--${platform.id}`;
      link.href = platform.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.setAttribute("aria-label", `Open ${platform.name} to browse options for ${meal.name}`);

      const mark = document.createElement("span");
      mark.className = "online-store-mark";
      mark.setAttribute("aria-hidden", "true");
      mark.textContent = platform.mark;

      const name = document.createElement("span");
      name.className = "online-store-name";
      name.textContent = platform.name;

      const arrow = document.createElement("span");
      arrow.className = "online-store-arrow";
      arrow.setAttribute("aria-hidden", "true");
      arrow.textContent = "↗";
      link.append(mark, name, arrow);
      return link;
    }),
  );

  const videoLink = $("meal-video-link");
  const videoQuery = `${meal.name} recipe how to make`;
  videoLink.href = `https://www.youtube.com/results?search_query=${encodeURIComponent(videoQuery)}`;
  videoLink.setAttribute("aria-label", `Search YouTube for ${meal.name} recipe videos`);

  $("plan-screen").hidden = true;
  $("meal-detail-screen").hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function fillRecipeList(list, values, emptyMessage) {
  list.replaceChildren();
  const entries = Array.isArray(values) ? values.filter((value) => typeof value === "string" && value.trim()) : [];
  if (!entries.length) {
    const item = document.createElement("li");
    item.textContent = emptyMessage;
    list.append(item);
    return;
  }

  list.replaceChildren(
    ...entries.map((value) => {
      const item = document.createElement("li");
      item.textContent = value;
      return item;
    }),
  );
}

function setAccount(email) {
  currentAccount = email;
  $("account-bar").hidden = false;
  $("account-identity").hidden = !email;
  $("guest-note").hidden = Boolean(email);
  $("account-email").textContent = email || "";
}

function applyProfile(profile) {
  if (!profile) return;
  $("age").value = profile.age;
  $("sex").value = profile.sex;
  $("height").value = profile.height_cm;
  $("weight").value = profile.weight_kg;
  $("activity").value = profile.activity;
  $("goal").value = profile.goal;
  $("diet").value = profile.diet;
  $("likes").value = profile.likes.join(", ");
  $("dislikes").value = profile.dislikes.join(", ");
  $("cuisines").value = profile.cuisines.join(", ");
  $("tastes").value = profile.taste_preferences.join(", ");
  $("budget").value = profile.budget_per_meal_inr ?? "";
  $("minutes").value = profile.max_cooking_minutes ?? "";

  const allergies = new Set(profile.allergies);
  document.querySelectorAll("#allergies input").forEach((input) => {
    input.checked = allergies.has(input.value);
  });
}

async function restoreSession() {
  await loadAllergens();
  const response = await fetch("/api/auth/me");
  if (!response.ok) {
    throw new Error("Unable to check your sign-in session");
  }
  const session = await response.json();
  if (session.authenticated && !guestMode) {
    setAccount(session.email);
    applyProfile(session.profile);
    showProfile();
  } else if (!guestMode) {
    showLogin();
  }
}

async function submitAuth(event) {
  event.preventDefault();
  const button = $("auth-submit");
  button.disabled = true;
  $("auth-error").hidden = true;

  try {
    const endpoint = authMode === "register" ? "/api/auth/register" : "/api/auth/login";
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: $("auth-email").value,
        password: $("auth-password").value,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((issue) => issue.msg).join(", ")
        : data.detail;
      throw new Error(detail || "Unable to sign in");
    }

    guestMode = false;
    setAccount(data.email);
    applyProfile(data.profile);
    showProfile();
  } catch (error) {
    $("auth-error").textContent = error.message;
    $("auth-error").hidden = false;
  } finally {
    button.disabled = false;
  }
}

function continueAsGuest() {
  guestMode = true;
  $("profile-form").reset();
  setAccount(null);
  $("form-error").hidden = true;
  showProfile();
}

async function logOut() {
  try {
    const response = await fetch("/api/auth/logout", { method: "POST" });
    if (!response.ok) throw new Error("Unable to log out");
    $("profile-form").reset();
    $("auth-form").reset();
    guestMode = false;
    setAccount(null);
    setAuthMode("login");
    showLogin();
  } catch (error) {
    $("form-error").textContent = error.message;
    $("form-error").hidden = false;
  }
}

function splitValues(id) {
  return $(id).value
    .split(",")
    .map((value) => value.trim())
    .filter(Boolean);
}

async function generatePlan(event) {
  event.preventDefault();
  const button = $("generate");
  $("form-error").hidden = true;
  button.disabled = true;
  button.textContent = "Generating...";

  const days = Number($("days").value);
  const mealSlots = [
    "breakfast",
    "morning-snack",
    "lunch",
    "evening-snack",
    "dinner",
    "midnight-snack",
  ];
  const allergies = [...document.querySelectorAll("#allergies input:checked")].map(
    (input) => input.value
  );

  const budget = $("budget").value ? Number($("budget").value) : null;
  const minutes = $("minutes").value ? Number($("minutes").value) : null;
  const payload = {
    profile: {
      age: Number($("age").value),
      sex: $("sex").value,
      height_cm: Number($("height").value),
      weight_kg: Number($("weight").value),
      activity: $("activity").value,
      goal: $("goal").value,
      diet: $("diet").value,
      allergies,
      likes: splitValues("likes"),
      dislikes: splitValues("dislikes"),
      cuisines: splitValues("cuisines"),
      taste_preferences: splitValues("tastes"),
      budget_per_meal_inr: budget,
      max_cooking_minutes: minutes,
    },
    days,
    meal_slots: mealSlots,
  };

  try {
    if (currentAccount) {
      const profileResponse = await fetch("/api/profile", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload.profile),
      });
      if (!profileResponse.ok) {
        const errorData = await profileResponse.json();
        throw new Error(errorData.detail || "Unable to save your profile");
      }
    }

    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) throw new Error("Unable to generate plan");
    const data = await response.json();
    renderPlan(data, days);
    $("health-warning").hidden = true;
    $("profile-screen").hidden = true;
    $("plan-screen").hidden = false;
    $("meal-detail-screen").hidden = true;
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (error) {
    $("form-error").textContent = `Could not save your profile or generate a plan: ${error.message}`;
    $("form-error").hidden = false;
  } finally {
    button.disabled = false;
    button.innerHTML = "Generate meal plan <span>→</span>";
  }
}

function renderPlan(data, days) {
  currentMeals = data.plan.flatMap((day) => day.meals.map((meal) => ({ ...meal, day: day.day })));
  let mealIndex = 0;

  $("plan-title").textContent = days === 1 ? "One-day plan" : `${days}-day plan`;
  $("coverage").textContent = `${Math.round(data.coverage * 100)}% slot coverage`;

  $("targets").innerHTML = `
    <div class="target"><strong>${Math.round(data.targets.calories)}</strong><span>Calories / day</span></div>
    <div class="target"><strong>${data.targets.protein}g</strong><span>Protein</span></div>
    <div class="target"><strong>${data.targets.carbs}g</strong><span>Carbohydrates</span></div>
    <div class="target"><strong>${data.targets.fat}g</strong><span>Fat</span></div>
  `;

  const pricingNote = $("pricing-note");
  pricingNote.textContent = `Sample prices converted at 1 USD = ₹${data.pricing.usd_to_inr_rate.toFixed(2)} (rate date: ${data.pricing.rate_date}); these are not live Indian grocery prices. `;
  const rateLink = document.createElement("a");
  rateLink.href = data.pricing.source_url;
  rateLink.target = "_blank";
  rateLink.rel = "noopener noreferrer";
  rateLink.textContent = "Exchange-rate source";
  pricingNote.append(rateLink);

  const warning = $("warnings");
  if (data.warnings.length) {
    warning.hidden = false;
    warning.textContent = `Safety notice: ${data.warnings.length} incompatible or insufficiently documented item${data.warnings.length === 1 ? "" : "s"} were excluded.`;
  } else {
    warning.hidden = true;
  }

  $("day-tabs").innerHTML = data.plan.map((day, index) => `
    <button
      id="day-tab-${day.day}"
      class="day-tab"
      type="button"
      role="tab"
      aria-selected="${index === 0}"
      aria-controls="day-panel-${day.day}"
      tabindex="${index === 0 ? 0 : -1}"
    >Day ${day.day}</button>
  `).join("");

  $("plan").innerHTML = data.plan.map((day, dayIndex) => `
    <section
      id="day-panel-${day.day}"
      class="day"
      role="tabpanel"
      aria-labelledby="day-tab-${day.day}"
      ${dayIndex === 0 ? "" : "hidden"}
    >
      <div class="meal-grid">
        ${day.meals.map((meal) => {
          const index = mealIndex++;
          return `
          <article class="meal-card">
            <button class="meal-open-button" type="button" data-meal-index="${index}" aria-label="View recipe and order options for ${meal.name}"></button>
            <figure class="meal-photo">
              <img src="${meal.image}" alt="Illustrative photo of ${meal.name}" loading="lazy" decoding="async" />
              <figcaption>
                <a href="${meal.image_source}" target="_blank" rel="noopener noreferrer">Photo: ${meal.image_credit}</a>
                <a href="${meal.image_license_url}" target="_blank" rel="noopener noreferrer">${meal.image_license}</a>
              </figcaption>
            </figure>
            <div class="slot">${meal.slot.replace("-", " ")}</div>
            <h4>${meal.name}</h4>
            <div class="meta">
              <span>${meal.calories} kcal</span>
              <span>${meal.protein}g protein</span>
              <span>${meal.minutes} min</span>
              <span>${INR_FORMATTER.format(meal.budget_inr)}</span>
            </div>
          </article>
        `;
        }).join("")}
      </div>
    </section>
  `).join("");
}

$("day-tabs").addEventListener("click", (event) => {
  const tab = event.target.closest('[role="tab"]');
  if (tab) selectPlanDay(tab);
});

$("day-tabs").addEventListener("keydown", (event) => {
  const tabs = [...$("day-tabs").querySelectorAll('[role="tab"]')];
  const currentIndex = tabs.indexOf(event.target);
  if (currentIndex < 0 || !tabs.length) return;

  let nextIndex;
  if (event.key === "ArrowRight") nextIndex = (currentIndex + 1) % tabs.length;
  else if (event.key === "ArrowLeft") nextIndex = (currentIndex - 1 + tabs.length) % tabs.length;
  else if (event.key === "Home") nextIndex = 0;
  else if (event.key === "End") nextIndex = tabs.length - 1;
  else return;

  event.preventDefault();
  tabs[nextIndex].focus();
  selectPlanDay(tabs[nextIndex]);
});

function selectPlanDay(selectedTab) {
  const tabs = $("day-tabs").querySelectorAll('[role="tab"]');
  tabs.forEach((tab) => {
    const selected = tab === selectedTab;
    tab.setAttribute("aria-selected", String(selected));
    tab.tabIndex = selected ? 0 : -1;
    $(tab.getAttribute("aria-controls")).hidden = !selected;
  });
}

$("plan").addEventListener("click", (event) => {
  const button = event.target.closest(".meal-open-button");
  if (button) showMealDetails(Number(button.dataset.mealIndex));
});
$("auth-form").addEventListener("submit", submitAuth);
$("auth-toggle").addEventListener("click", () => {
  setAuthMode(authMode === "login" ? "register" : "login");
});
$("guest-button").addEventListener("click", continueAsGuest);
$("logout-button").addEventListener("click", logOut);
$("profile-form").addEventListener("submit", generatePlan);
$("back-to-profile").addEventListener("click", showProfile);
$("back-to-plan").addEventListener("click", () => {
  $("meal-detail-screen").hidden = true;
  $("plan-screen").hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
});
setAuthMode("login");
restoreSession().catch((error) => {
  showLogin();
  $("auth-error").textContent = error.message;
  $("auth-error").hidden = false;
});
