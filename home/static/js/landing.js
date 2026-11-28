document.addEventListener("DOMContentLoaded", () => {
    const menuButton = document.querySelector(".menu-toggle");
    const menu = document.querySelector("#primary-menu");

    if (menuButton instanceof HTMLButtonElement && menu instanceof HTMLElement) {
        menuButton.addEventListener("click", () => {
            const isExpanded = menuButton.getAttribute("aria-expanded") === "true";
            menuButton.setAttribute("aria-expanded", String(!isExpanded));
            menuButton.setAttribute("aria-label", isExpanded ? "Abrir menu" : "Fechar menu");
            menu.classList.toggle("is-open", !isExpanded);
        });

        menu.addEventListener("click", (event) => {
            if (event.target instanceof HTMLAnchorElement) {
                menu.classList.remove("is-open");
                menuButton.setAttribute("aria-expanded", "false");
                menuButton.setAttribute("aria-label", "Abrir menu");
            }
        });
    }

    const year = document.querySelector("#current-year");
    if (year) {
        year.textContent = String(new Date().getFullYear());
    }

    const revealElements = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) {
        revealElements.forEach((element) => element.classList.add("is-visible"));
        return;
    }

    const revealObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.14 });

    revealElements.forEach((element) => revealObserver.observe(element));
});
