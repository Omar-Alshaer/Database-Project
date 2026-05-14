document.querySelectorAll("[data-open-modal]").forEach((button) => {
    button.addEventListener("click", () => {
        const modal = document.getElementById(button.dataset.openModal);
        if (modal && typeof modal.showModal === "function") {
            modal.showModal();
        }
    });
});

document.querySelectorAll("[data-auto-open]").forEach((modal) => {
    if (typeof modal.showModal === "function") {
        modal.showModal();
    } else {
        modal.setAttribute("open", "");
    }
});

document.querySelectorAll("[data-close-modal]").forEach((button) => {
    button.addEventListener("click", () => {
        const modal = button.closest("dialog");
        if (modal && typeof modal.close === "function") {
            modal.close();
        }
    });
});

document.querySelectorAll(".modal-shell").forEach((modal) => {
    modal.addEventListener("click", (event) => {
        if (event.target === modal && !modal.dataset.static && typeof modal.close === "function") {
            modal.close();
        }
    });
});
