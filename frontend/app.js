const $ = (id) => document.getElementById(id);

async function loadAllergens() {
  const response = await fetch("/api/allergens");
  const data = await response.json();
  $("allergies").innerHTML = data.allergens
    .map((allergy) => `<label class="chip"><input type="checkbox" value="${allergy}" />${allergy}</label>`)
    .join("");
}

function splitValues(id) {
  return $(id).value
    .split(",")
    .map((value) => value.trim())
    .filter(Boolean);
}

async function generatePlan() {
  const button = $("generate");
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
      budget_per_meal: budget,
      max_cooking_minutes: minutes,
    },
    days,
    meal_slots: mealSlots,
  };

  try {
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) throw new Error("Unable to generate plan");
    const data = await response.json();
    renderPlan(data, days);
  } catch (error) {
    $("plan").innerHTML = `<div class="empty"><h3>Could not generate a plan</h3><p>${error.message}</p></div>`;
  } finally {
    button.disabled = false;
    button.innerHTML = "Generate meal plan <span>→</span>";
  }
}

function renderPlan(data, days) {
  $("plan-title").textContent = days === 1 ? "One-day plan" : `${days}-day plan`;
  $("coverage").textContent = `${Math.round(data.coverage * 100)}% slot coverage`;

  $("targets").innerHTML = `
    <div class="target"><strong>${Math.round(data.targets.calories)}</strong><span>Calories / day</span></div>
    <div class="target"><strong>${data.targets.protein}g</strong><span>Protein</span></div>
    <div class="target"><strong>${data.targets.carbs}g</strong><span>Carbohydrates</span></div>
    <div class="target"><strong>${data.targets.fat}g</strong><span>Fat</span></div>
  `;

  const warning = $("warnings");
  if (data.warnings.length) {
    warning.hidden = false;
    warning.textContent = `Safety notice: ${data.warnings.length} incompatible or insufficiently documented item${data.warnings.length === 1 ? "" : "s"} were excluded.`;
  } else {
    warning.hidden = true;
  }

  $("plan").innerHTML = data.plan.map((day) => `
    <section class="day">
      <h3>Day ${day.day}</h3>
      <div class="meal-grid">
        ${day.meals.map((meal) => `
          <article class="meal-card">
            <div class="slot">${meal.slot.replace("-", " ")}</div>
            <h4>${meal.name}</h4>
            <div class="meta">
              <span>${meal.calories} kcal</span>
              <span>${meal.protein}g protein</span>
              <span>${meal.minutes} min</span>
              <span>$${meal.budget}</span>
            </div>
          </article>
        `).join("")}
      </div>
    </section>
  `).join("");
}

$("generate").addEventListener("click", generatePlan);
loadAllergens();
