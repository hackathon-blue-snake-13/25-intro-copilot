document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const messageDiv = document.getElementById("message");

  // Function to fetch activities from API
  async function fetchActivities() {
    try {
      const response = await fetch("/activities");
      if (!response.ok) {
        throw new Error(`Failed to load activities: ${response.status}`);
      }
      const activities = await response.json();

      // Clear loading message
      activitiesList.innerHTML = "";
      const selectedActivity = activitySelect.value;
      activitySelect.replaceChildren(activitySelect.options[0]);

      // Populate activities list
      Object.entries(activities).forEach(([name, details]) => {
        const activityCard = document.createElement("div");
        activityCard.className = "activity-card";

        const spotsLeft = details.max_participants - details.participants.length;
        activityCard.innerHTML = `
          <h4>${name}</h4>
          <p>${details.description}</p>
          <p><strong>Schedule:</strong> ${details.schedule}</p>
          <p class="availability"><strong>Availability:</strong> <span>${spotsLeft}</span> spots left</p>
          <div class="participants-section">
            <strong>Current Participants (<span class="participant-count">${details.participants.length}</span>/${details.max_participants}):</strong>
            <ul class="participants-list"></ul>
            <p class="participant-error" role="alert" hidden></p>
          </div>
        `;

        const participantsList = activityCard.querySelector(".participants-list");
        const participantError = activityCard.querySelector(".participant-error");
        details.participants.forEach((participant) => {
          const item = document.createElement("li");
          const email = document.createElement("span");
          email.textContent = participant;
          const removeButton = document.createElement("button");
          removeButton.type = "button";
          removeButton.className = "remove-participant";
          removeButton.setAttribute("aria-label", `Unregister ${participant} from ${name}`);
          removeButton.title = `Unregister ${participant}`;
          removeButton.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
            <path d="M4 7h16M9 7V4h6v3m3 0-1 13H7L6 7m4 4v5m4-5v5" />
          </svg>`;
          removeButton.addEventListener("click", async () => {
            removeButton.disabled = true;
            participantError.hidden = true;
            try {
              const response = await fetch(
                `/activities/${encodeURIComponent(name)}/signup?email=${encodeURIComponent(participant)}`,
                { method: "DELETE" }
              );
              const result = await response.json();
              if (!response.ok) {
                throw new Error(result.detail || "Failed to unregister participant.");
              }
              details.participants = details.participants.filter((email) => email !== participant);
              participantsList.querySelectorAll("li").forEach((row) => {
                if (row.firstElementChild.textContent === participant) row.remove();
              });
              activityCard.querySelector(".participant-count").textContent = details.participants.length;
              activityCard.querySelector(".availability span").textContent =
                details.max_participants - details.participants.length;
            } catch (error) {
              participantError.textContent = error.message || "Failed to unregister participant.";
              participantError.hidden = false;
              removeButton.disabled = false;
              console.error("Error unregistering participant:", error);
            }
          });
          item.append(email, removeButton);
          participantsList.appendChild(item);
        });

        activitiesList.appendChild(activityCard);

        // Add option to select dropdown
        const option = document.createElement("option");
        option.value = name;
        option.textContent = name;
        activitySelect.appendChild(option);
      });
      activitySelect.value = selectedActivity;
    } catch (error) {
      activitiesList.innerHTML = "<p>Failed to load activities. Please try again later.</p>";
      console.error("Error fetching activities:", error);
    }
  }

  // Handle form submission
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const activity = document.getElementById("activity").value;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(activity)}/signup?email=${encodeURIComponent(email)}`,
        {
          method: "POST",
        }
      );

      const result = await response.json();

      if (response.ok) {
        messageDiv.textContent = result.message;
        messageDiv.className = "success";
        signupForm.reset();
        await fetchActivities();
      } else {
        messageDiv.textContent = result.detail || "An error occurred";
        messageDiv.className = "error";
      }

      messageDiv.classList.remove("hidden");

      // Hide message after 5 seconds
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
    } catch (error) {
      messageDiv.textContent = "Failed to sign up. Please try again.";
      messageDiv.className = "error";
      messageDiv.classList.remove("hidden");
      console.error("Error signing up:", error);
    }
  });

  // Initialize app
  fetchActivities();
});
