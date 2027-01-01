/* SmartPark mobile navigation and responsive tools; no application/API changes. */
(() => {
    "use strict";
    function initialize() {
        if (document.getElementById("spMobileToolbar")) return;
        const mobile = window.matchMedia("(max-width: 900px)");
        const sidebar = document.querySelector(".app-sidebar");
        const body = document.body;
        const toolbar = document.createElement("div");
        toolbar.id = "spMobileToolbar";
        toolbar.className = "sp-mobile-toolbar";
        toolbar.setAttribute("role", "group");
        toolbar.setAttribute("aria-label", "Mobile controls");
        const tools = document.createElement("div");
        tools.className = "sp-mobile-tools-group";
        const toggle = document.createElement("button");
        toggle.type = "button";
        toggle.className = "sp-mobile-menu";
        const tamil = () => document.documentElement.lang === "ta";
        const icon = (open) => '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="' +
            (open ? "M5 5l14 14M19 5L5 19" : "M3 6h18M3 12h18M3 18h18") +
            '"/></svg><span>' + (tamil() ? (open ? "மூடு" : "மெனு") : (open ? "Close" : "Menu")) + "</span>";
        const overlay = document.createElement("div");
        overlay.className = "sp-mobile-overlay";
        overlay.setAttribute("aria-hidden", "true");
        const existingControls = Array.from(document.querySelectorAll(".sp-theme-toggle,.sp-language-toggle"));
        const originals = existingControls.map(el => ({ el, parent: el.parentNode, next: el.nextSibling }));
        if (sidebar) {
            sidebar.id ||= "spMobileSidebar";
            sidebar.classList.add("sp-mobile-sidebar");
            body.classList.add("sp-mobile-enhanced");
            if (sidebar.parentElement !== body) sidebar.parentElement.classList.add("sp-mobile-shell");
            Array.from(sidebar.parentElement.children).forEach(el => {
                if (el !== sidebar && el.matches("main,.workspace-main,.dashboard-main,.main-content,.workspace-content")) el.classList.add("sp-mobile-main");
            });
            toggle.setAttribute("aria-controls", sidebar.id);
            toolbar.append(toggle);
        }
        toolbar.append(tools);
        body.append(overlay, toolbar);
        function opened() { return body.classList.contains("sp-mobile-nav-open"); }
        function close(restore = false) {
            body.classList.remove("sp-mobile-nav-open");
            if (!sidebar) return;
            toggle.innerHTML = icon(false);
            toggle.setAttribute("aria-expanded", "false");
            toggle.setAttribute("aria-label", tamil() ? "மெனுவை திறக்கவும்" : "Open navigation menu");
            if (restore && mobile.matches) toggle.focus();
            sidebar.inert = mobile.matches;
        }
        function open() {
            if (!sidebar || !mobile.matches) return;
            sidebar.inert = false;
            body.classList.add("sp-mobile-nav-open");
            toggle.innerHTML = icon(true);
            toggle.setAttribute("aria-expanded", "true");
            toggle.setAttribute("aria-label", tamil() ? "மெனுவை மூடவும்" : "Close navigation menu");
            sidebar.querySelector("a,button")?.focus({preventScroll: true});
        }
        function update() {
            close();
            if (mobile.matches && (sidebar || existingControls.length)) {
                body.classList.add("sp-mobile-tools");
                toolbar.hidden = false;
                existingControls.forEach(el => tools.append(el));
            } else {
                body.classList.remove("sp-mobile-tools");
                toolbar.hidden = true;
                originals.slice().reverse().forEach(({el,parent,next}) => {
                    if (next && next.parentNode === parent) parent.insertBefore(el,next);
                    else parent.append(el);
                });
            }
        }
        toggle.addEventListener("click", () => opened() ? close(true) : open());
        overlay.addEventListener("click", () => close(true));
        document.addEventListener("keydown", e => {
            if (e.key === "Escape" && opened()) close(true);
        });
        sidebar?.addEventListener("click", e => {
            if (mobile.matches && e.target.closest("a")) close(true);
        });
        if (sidebar && typeof MutationObserver !== "undefined") {
            let previousLanguage = document.documentElement.lang;
            new MutationObserver(() => {
                const nextLanguage = document.documentElement.lang;
                if (previousLanguage === nextLanguage) return;
                previousLanguage = nextLanguage;
                toggle.innerHTML = icon(opened());
                toggle.setAttribute("aria-label", tamil()
                    ? (opened() ? "மெனுவை மூடவும்" : "மெனுவை திறக்கவும்")
                    : (opened() ? "Close navigation menu" : "Open navigation menu"));
            }).observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});
        }
        window.addEventListener("pageshow", update);
        if (mobile.addEventListener) mobile.addEventListener("change", update);
        else mobile.addListener(update);
        update();

        /* Existing scroll wrappers stay in place, and are keyboard-scrollable. */
        document.querySelectorAll(".history-table-wrapper,.booking-table-wrapper,.analytics-table-wrapper,.table-wrapper,.table-responsive").forEach(el => {
            if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "0");
            if (!el.hasAttribute("aria-label")) el.setAttribute("aria-label", "Scrollable table");
        });
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
    else initialize();
})();
